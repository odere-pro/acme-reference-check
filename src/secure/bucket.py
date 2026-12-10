from __future__ import annotations

import json
import math
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from secure import codes
from secure.auth import App, Receive, Scope, Send
from secure.errors import BadSecureConfig

RATE_LIMITED = codes.RATE_LIMITED
MAX_CALLERS = 1024
NO_CALLER = "unknown"
CLAIMS_KEY = "claims"
LIMITED_BODY = json.dumps({"error_code": RATE_LIMITED}, separators=(",", ":")).encode()


@dataclass
class TokenBucket:
    rate_per_s: float
    burst: int
    monotonic: Callable[[], float] = time.monotonic
    _callers: dict[str, tuple[float, float]] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        if self.rate_per_s <= 0 or self.burst < 1:
            raise BadSecureConfig

    def take(self, caller: str) -> bool:
        now = self.monotonic()
        tokens, last = self._callers.pop(caller, (float(self.burst), now))
        if len(self._callers) >= MAX_CALLERS:
            self._callers.pop(next(iter(self._callers)))
        tokens = min(float(self.burst), tokens + (now - last) * self.rate_per_s)
        allowed = tokens >= 1.0
        self._callers[caller] = (tokens - 1.0 if allowed else tokens, now)
        return allowed

    def wait_s(self, caller: str) -> int:
        tokens = self._callers.get(caller, (float(self.burst), 0.0))[0]
        return max(1, math.ceil((1.0 - tokens) / self.rate_per_s))


def caller(scope: Scope) -> str:
    claims = (scope.get("state") or {}).get(CLAIMS_KEY)
    sub = claims.get("sub") if isinstance(claims, dict) else None
    if isinstance(sub, str):
        return "sub:" + sub
    client = scope.get("client")
    return "addr:" + str(client[0]) if client else NO_CALLER


class RateLimitMiddleware:
    def __init__(
        self,
        app: App,
        bucket: TokenBucket,
        on_refuse: Callable[[str], object],
        open_paths: frozenset[str] = frozenset(),
    ) -> None:
        self.app = app
        self.bucket = bucket
        self.on_refuse = on_refuse
        self.open_paths = open_paths

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("path") in self.open_paths:
            await self.app(scope, receive, send)
            return
        key = caller(scope)
        if self.bucket.take(key):
            await self.app(scope, receive, send)
            return
        self.on_refuse(RATE_LIMITED)
        headers = [(b"content-type", b"application/json"), (b"retry-after", str(self.bucket.wait_s(key)).encode())]
        await send({"type": "http.response.start", "status": 429, "headers": headers})
        await send({"type": "http.response.body", "body": LIMITED_BODY})
