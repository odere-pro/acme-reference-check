import asyncio
import base64
import json
from collections.abc import MutableMapping
from datetime import UTC, datetime
from functools import cache
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey

from secure import BadSecureConfig
from secure.token import CLAIMS_KEY, BearerAuth, BearerMiddleware

pytestmark = pytest.mark.req("R-M10")

ISSUER = "sign-on-test-issuer"
AUDIENCE = "refgap-api"
SUBJECT = "clinician-0001"
KID = "test-kid-1"
NOW = datetime(2026, 12, 1, 9, 0, tzinfo=UTC).timestamp()


@cache
def private_key(name: str = "good") -> RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def jwks(name: str = "good", kid: str = KID) -> dict[str, Any]:
    public = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private_key(name).public_key()))
    return {"keys": [{**public, "kid": kid, "alg": "RS256", "use": "sig"}]}


def claims(**changes: Any) -> dict[str, Any]:
    base = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "sub": SUBJECT,
        "exp": int(NOW) + 300,
        "iat": int(NOW),
        "clinician_id": SUBJECT,
    }
    return {key: value for key, value in {**base, **changes}.items() if value is not None}


def token(key: str = "good", kid: str | None = KID, **changes: Any) -> str:
    headers = {"kid": kid} if kid else {}
    return jwt.encode(claims(**changes), private_key(key), algorithm="RS256", headers=headers)


def bearer(value: str) -> dict[str, str]:
    return {"authorization": f"Bearer {value}"}


def auth(**changes: Any) -> BearerAuth:
    values: dict[str, Any] = {"issuer": ISSUER, "audience": AUDIENCE, "jwks": jwks(), "now": lambda: NOW}
    return BearerAuth(**{**values, **changes})


def unsigned(algorithm: str) -> str:
    def part(value: dict[str, Any]) -> str:
        return base64.urlsafe_b64encode(json.dumps(value).encode()).rstrip(b"=").decode()

    body = {"iss": ISSUER, "aud": AUDIENCE, "sub": SUBJECT, "exp": int(NOW) + 300}
    return f"{part({'alg': algorithm, 'typ': 'JWT'})}.{part(body)}."


def test_a_good_token_passes_with_its_claims() -> None:
    verdict = auth().verify("Bearer " + token())
    assert verdict.ok
    assert verdict.claims["sub"] == SUBJECT


def test_a_token_without_kid_uses_the_one_key() -> None:
    assert auth().verify("Bearer " + token(kid=None)).ok


@pytest.mark.parametrize(
    ("header", "reason"),
    [
        (None, "no_credential"),
        ("", "no_credential"),
        ("Basic abc", "no_credential"),
        ("Bearer not-a-jwt", "bad_token"),
        ("Bearer " + token(exp=int(NOW) - 1), "expired_token"),
        ("Bearer " + token(exp=int(NOW) + 3601), "long_lifetime"),
        ("Bearer " + token(nbf=int(NOW) + 60), "expired_token"),
        ("Bearer " + token(iss="other-test-issuer"), "bad_issuer"),
        ("Bearer " + token(aud="other-api"), "bad_audience"),
        ("Bearer " + token(key="other"), "bad_signature"),
        ("Bearer " + token(kid="other-kid"), "unknown_key"),
        ("Bearer " + token(sub=None), "bad_token"),
        ("Bearer " + token(sub=" "), "bad_token"),
        ("Bearer " + token(sub="has space"), "bad_token"),
        ("Bearer " + token(sub="user@host"), "bad_token"),
        ("Bearer " + unsigned("none"), "bad_algorithm"),
        ("Bearer " + jwt.encode({"sub": SUBJECT}, "k" * 32, algorithm="HS256"), "bad_algorithm"),
    ],
)
def test_a_bad_token_gives_its_reason_code(header: str | None, reason: str) -> None:
    verdict = auth().verify(header)
    assert not verdict.ok
    assert verdict.reason == reason
    assert dict(verdict.claims) == {}


@pytest.mark.parametrize(
    "changes",
    [{"issuer": ""}, {"audience": " "}, {"jwks": {}}, {"jwks": {"keys": [{"kty": "RSA"}]}}],
)
def test_a_bad_sign_on_config_is_refused_at_build(changes: dict[str, Any]) -> None:
    with pytest.raises(BadSecureConfig):
        auth(**changes)


def test_repr_shows_no_key() -> None:
    assert jwks()["keys"][0]["n"] not in repr(auth())


async def _call(middleware: BearerMiddleware, scope: MutableMapping[str, Any]) -> list[dict[str, Any]]:
    sent: list[dict[str, Any]] = []

    async def receive() -> dict[str, Any]:
        return {"type": "http.request"}

    async def send(message: MutableMapping[str, Any]) -> None:
        sent.append(dict(message))

    await middleware(scope, receive, send)
    return sent


def test_the_middleware_passes_claims_and_refuses_with_a_code() -> None:
    seen: list[dict[str, Any]] = []
    reasons: list[str] = []

    async def app(scope: MutableMapping[str, Any], receive: Any, send: Any) -> None:
        seen.append(scope["state"][CLAIMS_KEY])

    middleware = BearerMiddleware(app, auth(), reasons.append)
    good = {"type": "http", "path": "/v1/check", "headers": [(b"authorization", f"Bearer {token()}".encode())]}
    asyncio.run(_call(middleware, good))
    assert seen[0]["sub"] == SUBJECT
    sent = asyncio.run(_call(middleware, {"type": "http", "path": "/v1/check", "headers": []}))
    assert sent[0]["status"] == 401
    assert (b"www-authenticate", b'Bearer realm="api"') in sent[0]["headers"]
    assert sent[1]["body"] == b'{"error_code":"unauthorized"}'
    assert reasons == ["no_credential"]
