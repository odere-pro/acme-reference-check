from __future__ import annotations

import binascii
import hmac
import json
import time
from base64 import b64decode
from collections.abc import Awaitable, Callable, MutableMapping
from dataclasses import dataclass, field
from typing import Any

from secure import codes
from secure.errors import BadSecureConfig

Scope = MutableMapping[str, Any]
Message = MutableMapping[str, Any]
Receive = Callable[[], Awaitable[Message]]
Send = Callable[[Message], Awaitable[None]]
App = Callable[[Scope, Receive, Send], Awaitable[None]]

SCHEME = "basic"
NO_CREDENTIAL = "no_credential"
BAD_CREDENTIAL = "bad_credential"
OPEN_PATHS = frozenset({"/health"})
REALM = b'Basic realm="api"'
POLICY_VIOLATION = 1008
MIN_PASSWORD_CHARS = 16
TOO_MANY_TRIES = "too_many_tries"
FREE_TRIES = 3
BASE_WAIT_S = 1.0
MAX_WAIT_S = 60.0
MAX_SOURCES = 1024
NO_SOURCE = "unknown"
REFUSED_BODY = json.dumps({"error_code": codes.UNAUTHORIZED}, separators=(",", ":")).encode()


def _pair(header: str) -> tuple[bytes, bytes] | None:
    scheme, _, token = header.strip().partition(" ")
    if scheme.lower() != SCHEME or not token.strip():
        return None
    try:
        user, colon, password = b64decode(token.strip(), validate=True).decode("utf-8").partition(":")
    except (binascii.Error, UnicodeDecodeError):
        return None
    return (user.encode(), password.encode()) if colon else None


@dataclass(frozen=True)
class BasicAuth:
    user: str = field(repr=False)
    password: str = field(repr=False)

    def __post_init__(self) -> None:
        if not self.user.strip() or ":" in self.user or len(self.password.strip()) < MIN_PASSWORD_CHARS:
            raise BadSecureConfig

    def check(self, header: str | None) -> bool:
        pair = _pair(header) if header else None
        if pair is None:
            return False
        user_ok = hmac.compare_digest(pair[0], self.user.encode())
        password_ok = hmac.compare_digest(pair[1], self.password.encode())
        return user_ok and password_ok


@dataclass
class Throttle:
    monotonic: Callable[[], float] = time.monotonic
    free_tries: int = FREE_TRIES
    base_s: float = BASE_WAIT_S
    cap_s: float = MAX_WAIT_S
    _fails: dict[str, tuple[int, float]] = field(default_factory=dict, repr=False)

    def blocked(self, source: str) -> bool:
        return self.monotonic() < self._fails.get(source, (0, 0.0))[1]

    def fail(self, source: str) -> None:
        count = self._fails.pop(source, (0, 0.0))[0] + 1
        if len(self._fails) >= MAX_SOURCES:
            self._fails.pop(next(iter(self._fails)))
        steps = count - self.free_tries
        wait = 0.0 if steps < 0 else min(self.base_s * 2**steps, self.cap_s)
        self._fails[source] = (count, self.monotonic() + wait)

    def success(self, source: str) -> None:
        self._fails.pop(source, None)


def _source(scope: Scope) -> str:
    client = scope.get("client")
    return str(client[0]) if client else NO_SOURCE


def _header(scope: Scope) -> str | None:
    for name, value in scope.get("headers", []):
        if name.lower() == b"authorization":
            return bytes(value).decode("latin-1")
    return None


async def _refuse(scope: Scope, send: Send) -> None:
    if scope["type"] == "websocket":
        await send({"type": "websocket.close", "code": POLICY_VIOLATION})
        return
    headers = [(b"content-type", b"application/json"), (b"www-authenticate", REALM)]
    await send({"type": "http.response.start", "status": 401, "headers": headers})
    await send({"type": "http.response.body", "body": REFUSED_BODY})


class BasicAuthMiddleware:
    def __init__(
        self,
        app: App,
        auth: BasicAuth,
        on_refuse: Callable[[str], object],
        open_paths: frozenset[str] = OPEN_PATHS,
        throttle: Throttle | None = None,
    ) -> None:
        self.app = app
        self.auth = auth
        self.on_refuse = on_refuse
        self.open_paths = open_paths
        self.throttle = throttle or Throttle()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] not in ("http", "websocket") or scope.get("path") in self.open_paths:
            await self.app(scope, receive, send)
            return
        source = _source(scope)
        if self.throttle.blocked(source):
            self.on_refuse(TOO_MANY_TRIES)
            await _refuse(scope, send)
            return
        header = _header(scope)
        if self.auth.check(header):
            self.throttle.success(source)
            await self.app(scope, receive, send)
            return
        if header is None:
            self.on_refuse(NO_CREDENTIAL)
        else:
            self.throttle.fail(source)
            self.on_refuse(BAD_CREDENTIAL)
        await _refuse(scope, send)
