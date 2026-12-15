from __future__ import annotations

from secure.auth import App, Message, Receive, Scope, Send

API_POLICY = "default-src 'none'; frame-ancestors 'none'"
DOCS_POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'"
)
FIXED = (
    (b"x-content-type-options", b"nosniff"),
    (b"x-frame-options", b"DENY"),
    (b"referrer-policy", b"no-referrer"),
    (b"cache-control", b"no-store"),
)
CSP = b"content-security-policy"
NAMES = frozenset({name for name, _ in FIXED} | {CSP})


def policy(path: str, docs_prefixes: tuple[str, ...]) -> str:
    return DOCS_POLICY if path.startswith(docs_prefixes) else API_POLICY


class SecurityHeadersMiddleware:
    def __init__(self, app: App, docs_prefixes: tuple[str, ...] = ()) -> None:
        self.app = app
        self.docs_prefixes = docs_prefixes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        csp = policy(scope.get("path", ""), self.docs_prefixes).encode()

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                kept = [(name, value) for name, value in message.get("headers", []) if name.lower() not in NAMES]
                message["headers"] = [*kept, *FIXED, (CSP, csp)]
            await send(message)

        await self.app(scope, receive, send_with_headers)
