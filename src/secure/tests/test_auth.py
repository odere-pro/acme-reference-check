import asyncio
import base64
from collections.abc import MutableMapping
from typing import Any

import pytest

from secure import MIN_PASSWORD_CHARS, BadSecureConfig, BasicAuth, BasicAuthMiddleware, Throttle, codes

pytestmark = pytest.mark.req("R-M10")

USER = "demo-user"
PASSWORD = "test-password-not-a-secret"
AUTH = BasicAuth(USER, PASSWORD)


def basic(user: str, password: str) -> str:
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        (basic(USER, PASSWORD), True),
        ("basic " + basic(USER, PASSWORD).split(" ")[1], True),
        (basic(USER, "wrong"), False),
        (basic("other", PASSWORD), False),
        (basic(USER, PASSWORD + "x"), False),
        (None, False),
        ("", False),
        ("Bearer abc", False),
        ("Basic", False),
        ("Basic !!!not-base64", False),
        ("Basic " + base64.b64encode(b"no-colon").decode(), False),
        ("Basic " + base64.b64encode(b"\xff\xfe:x").decode(), False),
    ],
)
def test_check_accepts_only_the_exact_user_and_password(header: str | None, expected: bool) -> None:
    assert AUTH.check(header) is expected


def test_a_password_with_a_colon_is_accepted() -> None:
    password = "a:b" + "c" * MIN_PASSWORD_CHARS
    assert BasicAuth(USER, password).check(basic(USER, password)) is True


@pytest.mark.parametrize(
    ("user", "password"),
    [("", PASSWORD), (USER, ""), ("  ", PASSWORD), ("a:b", PASSWORD), (USER, "p" * (MIN_PASSWORD_CHARS - 1))],
)
def test_an_empty_or_bad_credential_is_refused_at_build(user: str, password: str) -> None:
    with pytest.raises(BadSecureConfig):
        BasicAuth(user, password)


def test_repr_shows_no_credential() -> None:
    shown = repr(AUTH)
    assert USER not in shown
    assert PASSWORD not in shown


def test_unauthorized_is_a_code_of_secure() -> None:
    assert codes.UNAUTHORIZED in codes.CODES


class Recorder:
    def __init__(self) -> None:
        self.calls = 0

    async def __call__(self, scope: MutableMapping[str, Any], receive: Any, send: Any) -> None:
        self.calls += 1
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})


class FakeTime:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def run(
    scope_type: str, path: str, header: str | None, throttle: Throttle | None = None
) -> tuple[list[MutableMapping[str, Any]], Recorder, list[str]]:
    inner = Recorder()
    refused: list[str] = []
    middleware = BasicAuthMiddleware(
        inner, auth=AUTH, on_refuse=refused.append, throttle=throttle or Throttle(FakeTime())
    )
    headers = [] if header is None else [(b"authorization", header.encode())]
    sent: list[MutableMapping[str, Any]] = []

    async def receive() -> dict[str, Any]:
        return {"type": "http.request", "body": b""}

    async def send(message: MutableMapping[str, Any]) -> None:
        sent.append(message)

    scope = {"type": scope_type, "path": path, "headers": headers, "client": ("127.0.0.1", 50000)}
    asyncio.run(middleware(scope, receive, send))
    return sent, inner, refused


def test_middleware_passes_a_good_credential() -> None:
    sent, inner, refused = run("http", "/v1/check", basic(USER, PASSWORD))
    assert (inner.calls, refused, sent[0]["status"]) == (1, [], 200)


@pytest.mark.parametrize(("header", "reason"), [(None, "no_credential"), (basic(USER, "wrong"), "bad_credential")])
def test_middleware_refuses_with_401_and_calls_no_app(header: str | None, reason: str) -> None:
    sent, inner, refused = run("http", "/v1/check", header)
    assert inner.calls == 0
    assert refused == [reason]
    assert sent[0]["status"] == 401
    assert (b"www-authenticate", b'Basic realm="api"') in sent[0]["headers"]
    assert sent[1]["body"] == b'{"error_code":"unauthorized"}'


def test_middleware_keeps_an_open_path_open() -> None:
    sent, inner, refused = run("http", "/health", None)
    assert (inner.calls, refused, sent[0]["status"]) == (1, [], 200)


def test_middleware_passes_the_lifespan_scope() -> None:
    _, inner, refused = run("lifespan", "", None)
    assert (inner.calls, refused) == (1, [])


def test_middleware_closes_a_websocket_without_a_credential() -> None:
    sent, inner, refused = run("websocket", "/ws", None)
    assert (inner.calls, refused) == (0, ["no_credential"])
    assert sent == [{"type": "websocket.close", "code": 1008}]


def test_repeated_wrong_passwords_wait_longer_each_time() -> None:
    time = FakeTime()
    throttle = Throttle(time, free_tries=2, base_s=1.0, cap_s=4.0)
    reasons = [run("http", "/v1/check", basic(USER, "wrong"), throttle)[2][0] for _ in range(3)]
    assert reasons == ["bad_credential", "bad_credential", "too_many_tries"]
    time.now = 1.0
    assert run("http", "/v1/check", basic(USER, "wrong"), throttle)[2] == ["bad_credential"]
    assert run("http", "/v1/check", basic(USER, "wrong"), throttle)[2] == ["too_many_tries"]
    time.now = 3.0
    assert run("http", "/v1/check", basic(USER, "wrong"), throttle)[2] == ["bad_credential"]


def test_a_correct_credential_passes_while_the_shared_address_is_blocked() -> None:
    time = FakeTime()
    throttle = Throttle(time, free_tries=2, base_s=1.0, cap_s=60.0)
    for _ in range(10):
        run("http", "/v1/check", basic(USER, "wrong"), throttle)
    assert throttle.blocked("127.0.0.1") is True
    sent, inner, refused = run("http", "/v1/check", basic(USER, PASSWORD), throttle)
    assert (inner.calls, refused, sent[0]["status"]) == (1, [], 200)
    assert throttle.blocked("127.0.0.1") is False


def test_a_request_without_a_credential_on_a_blocked_address_is_no_credential() -> None:
    throttle = Throttle(FakeTime(), free_tries=0, base_s=5.0, cap_s=5.0)
    run("http", "/v1/check", basic(USER, "wrong"), throttle)
    assert run("http", "/v1/check", None, throttle)[2] == ["no_credential"]
    assert run("http", "/v1/check", basic(USER, "wrong"), throttle)[2] == ["too_many_tries"]


def test_the_wait_has_a_cap_and_each_source_has_its_own_count() -> None:
    time = FakeTime()
    throttle = Throttle(time, free_tries=1, base_s=1.0, cap_s=2.0)
    for _ in range(10):
        throttle.fail("10.0.0.1")
        time.now += 2.0
    throttle.fail("10.0.0.1")
    assert throttle.blocked("10.0.0.1") is True
    assert throttle.blocked("10.0.0.2") is False
    time.now += 2.0
    assert throttle.blocked("10.0.0.1") is False
