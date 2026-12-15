import asyncio
from collections.abc import MutableMapping
from typing import Any

import pytest

from secure.headers import API_POLICY, DOCS_POLICY, SecurityHeadersMiddleware, policy

pytestmark = pytest.mark.req("R-M10")

Message = MutableMapping[str, Any]


async def app(scope: Message, receive: Any, send: Any) -> None:
    await send({"type": "http.response.start", "status": 200, "headers": [(b"X-Frame-Options", b"SAMEORIGIN")]})
    await send({"type": "http.response.body", "body": b"{}"})


def run(path: str, kind: str = "http") -> list[Message]:
    sent: list[Message] = []

    async def send(message: Message) -> None:
        sent.append(message)

    async def receive() -> Message:
        return {"type": "http.request"}

    middleware = SecurityHeadersMiddleware(app, docs_prefixes=("/docs",))
    asyncio.run(middleware({"type": kind, "path": path}, receive, send))
    return sent


def test_outcome_the_middleware_sets_each_header_one_time() -> None:
    headers = run("/v1/check")[0]["headers"]
    names = [name for name, _ in headers]
    assert len(names) == len(set(names))
    assert dict(headers) == {
        b"x-content-type-options": b"nosniff",
        b"x-frame-options": b"DENY",
        b"referrer-policy": b"no-referrer",
        b"cache-control": b"no-store",
        b"content-security-policy": API_POLICY.encode(),
    }


def test_the_docs_path_gets_the_docs_policy_with_no_inline_script() -> None:
    assert policy("/docs/static/init.js", ("/docs",)) == DOCS_POLICY
    assert policy("/v1/check", ("/docs",)) == API_POLICY
    assert "script-src 'self';" in DOCS_POLICY
    assert dict(run("/docs")[0]["headers"])[b"content-security-policy"] == DOCS_POLICY.encode()


def test_the_middleware_passes_a_lifespan_scope() -> None:
    assert run("/", "lifespan")[0]["headers"] == [(b"X-Frame-Options", b"SAMEORIGIN")]
