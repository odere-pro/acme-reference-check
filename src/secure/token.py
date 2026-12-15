from __future__ import annotations

import re
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

import jwt

from secure.auth import NO_CREDENTIAL, POLICY_VIOLATION, REFUSED_BODY, App, Receive, Scope, Send
from secure.auth import _header as read_header
from secure.errors import BadSecureConfig

ALGORITHM = "RS256"
SCHEME = "bearer"
REALM = b'Bearer realm="api"'
OPEN_PATHS = frozenset({"/health"})
CLAIMS_KEY = "claims"
SUBJECT_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/+-]{0,99}")
REQUIRED = ("exp", "iss", "aud", "sub")
MALFORMED = "bad_token"
BAD_ALGORITHM = "bad_algorithm"
BAD_SIGNATURE = "bad_signature"
BAD_ISSUER = "bad_issuer"
BAD_AUDIENCE = "bad_audience"
EXPIRED = "expired_token"
UNKNOWN_KEY = "unknown_key"
LONG_LIFETIME = "long_lifetime"
MAX_LIFETIME_S = 3600.0
REASONS: dict[type[jwt.PyJWTError], str] = {
    jwt.InvalidSignatureError: BAD_SIGNATURE,
    jwt.InvalidIssuerError: BAD_ISSUER,
    jwt.InvalidAudienceError: BAD_AUDIENCE,
    jwt.InvalidAlgorithmError: BAD_ALGORITHM,
}


@dataclass(frozen=True)
class Verdict:
    reason: str = ""
    claims: Mapping[str, Any] = field(default_factory=dict, repr=False)

    @property
    def ok(self) -> bool:
        return not self.reason


def _keys(jwks: Mapping[str, Any]) -> dict[str, Any]:
    try:
        found = jwt.PyJWKSet.from_dict(dict(jwks)).keys
    except (jwt.PyJWKSetError, jwt.InvalidKeyError, TypeError, KeyError, ValueError):
        raise BadSecureConfig from None
    keys = {key.key_id or "": key.key for key in found if key.algorithm_name in (ALGORITHM, "RSA")}
    if not keys:
        raise BadSecureConfig
    return keys


def _token(header: str | None) -> str:
    scheme, _, token = (header or "").strip().partition(" ")
    return token.strip() if scheme.lower() == SCHEME else ""


@dataclass(frozen=True)
class BearerAuth:
    issuer: str
    audience: str
    jwks: Mapping[str, Any] = field(repr=False)
    now: Callable[[], float] = time.time
    leeway_s: float = 0.0
    max_lifetime_s: float = MAX_LIFETIME_S
    _keys: dict[str, Any] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if not self.issuer.strip() or not self.audience.strip():
            raise BadSecureConfig
        object.__setattr__(self, "_keys", _keys(self.jwks))

    def _key(self, token: str) -> Any:
        header = jwt.get_unverified_header(token)
        if header.get("alg") != ALGORITHM:
            raise jwt.InvalidAlgorithmError
        kid = header.get("kid")
        if kid is None and len(self._keys) == 1:
            return next(iter(self._keys.values()))
        if kid not in self._keys:
            raise LookupError
        return self._keys[kid]

    def _decode(self, token: str) -> dict[str, Any]:
        return jwt.decode(
            token,
            self._key(token),
            algorithms=[ALGORITHM],
            issuer=self.issuer,
            audience=self.audience,
            options={"require": list(REQUIRED), "verify_exp": False, "verify_nbf": False, "verify_iat": False},
        )

    def verify(self, header: str | None) -> Verdict:
        token = _token(header)
        if not token:
            return Verdict(NO_CREDENTIAL)
        try:
            claims = self._decode(token)
        except LookupError:
            return Verdict(UNKNOWN_KEY)
        except jwt.PyJWTError as error:
            return Verdict(REASONS.get(type(error), MALFORMED))
        now = self.now()
        if not isinstance(claims["exp"], int | float) or now > claims["exp"] + self.leeway_s:
            return Verdict(EXPIRED)
        if claims["exp"] - now > self.max_lifetime_s:
            return Verdict(LONG_LIFETIME)
        if isinstance(claims.get("nbf"), int | float) and now + self.leeway_s < claims["nbf"]:
            return Verdict(EXPIRED)
        if not isinstance(claims["sub"], str) or not SUBJECT_RE.fullmatch(claims["sub"]):
            return Verdict(MALFORMED)
        return Verdict(claims=claims)


async def _refuse(scope: Scope, send: Send) -> None:
    if scope["type"] == "websocket":
        await send({"type": "websocket.close", "code": POLICY_VIOLATION})
        return
    headers = [(b"content-type", b"application/json"), (b"www-authenticate", REALM)]
    await send({"type": "http.response.start", "status": 401, "headers": headers})
    await send({"type": "http.response.body", "body": REFUSED_BODY})


class BearerMiddleware:
    def __init__(
        self,
        app: App,
        auth: BearerAuth,
        on_refuse: Callable[[str], object],
        open_paths: frozenset[str] = OPEN_PATHS,
    ) -> None:
        self.app = app
        self.auth = auth
        self.on_refuse = on_refuse
        self.open_paths = open_paths

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] not in ("http", "websocket") or scope.get("path") in self.open_paths:
            await self.app(scope, receive, send)
            return
        verdict = self.auth.verify(read_header(scope))
        if verdict.ok:
            scope.setdefault("state", {})[CLAIMS_KEY] = dict(verdict.claims)
            await self.app(scope, receive, send)
            return
        self.on_refuse(verdict.reason)
        await _refuse(scope, send)
