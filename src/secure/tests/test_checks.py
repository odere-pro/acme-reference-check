import pytest

from secure import (
    BodyPolicy,
    GatewayRoutePolicy,
    LocalRoutePolicy,
    allowed_host,
    has_gateway_route,
    has_local_route,
    media_type_ok,
    size_ok,
)

pytestmark = pytest.mark.req("R-M10")


@pytest.mark.parametrize(
    ("kind", "host", "expected"),
    [
        ("ollama", "localhost", True),
        ("ollama", "127.0.0.1", True),
        ("ollama", "::1", True),
        ("ollama", "openrouter.ai", False),
        ("openrouter", "localhost", False),
        ("openai", "127.0.0.1", False),
    ],
)
def test_only_a_local_kind_on_a_local_host_is_a_local_route(kind: str, host: str, expected: bool) -> None:
    assert has_local_route(kind, host) is expected


def test_a_policy_changes_the_local_route() -> None:
    policy = LocalRoutePolicy(kind="llamafile", hosts=frozenset({"box.local"}))
    assert has_local_route("llamafile", "box.local", policy) is True
    assert has_local_route("ollama", "localhost", policy) is False


@pytest.mark.req("R-M4")
@pytest.mark.parametrize(
    ("kind", "host", "expected"),
    [
        ("openai_compatible", "ai-gateway.acme.example", True),
        ("openai_compatible", "evil.example", False),
        ("openai_compatible", "openrouter.ai", False),
        ("openrouter", "ai-gateway.acme.example", False),
        ("ollama", "ai-gateway.acme.example", False),
    ],
)
def test_only_the_gateway_kind_on_an_allowed_gateway_host_is_a_gateway_route(
    kind: str, host: str, expected: bool
) -> None:
    assert has_gateway_route(kind, host) is expected


@pytest.mark.req("R-M4")
def test_a_policy_changes_the_gateway_hosts() -> None:
    policy = GatewayRoutePolicy(hosts=frozenset({"Gateway.Example"}))
    assert has_gateway_route("openai_compatible", "gateway.example", policy) is True
    assert has_gateway_route("openai_compatible", "ai-gateway.acme.example", policy) is False


def test_a_host_must_be_in_the_allowlist() -> None:
    allowed = frozenset({"localhost", "openrouter.ai"})
    assert allowed_host("localhost", allowed) is True
    assert allowed_host("evil.example", allowed) is False
    assert allowed_host("localhost", frozenset()) is False


@pytest.mark.parametrize(
    ("content_type", "expected"),
    [
        ("application/json", True),
        ("application/fhir+json", True),
        ("Application/FHIR+JSON; charset=utf-8", True),
        ("  application/json  ", True),
        ("application/xml", False),
        ("text/plain", False),
        ("", False),
        ("x-application/hl7-v2+er7", False),
    ],
)
def test_only_a_json_media_type_is_ok(content_type: str, expected: bool) -> None:
    assert media_type_ok(content_type) is expected


@pytest.mark.parametrize(("size", "expected"), [(0, True), (1_048_576, True), (1_048_577, False)])
def test_a_body_up_to_the_limit_is_ok(size: int, expected: bool) -> None:
    assert size_ok(size) is expected


def test_a_policy_changes_the_body_limits() -> None:
    policy = BodyPolicy(max_bytes=4, media_types=frozenset({"text/plain"}))
    assert size_ok(4, policy) is True
    assert size_ok(5, policy) is False
    assert media_type_ok("text/plain", policy) is True
    assert media_type_ok("application/json", policy) is False
