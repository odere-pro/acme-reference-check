import asyncio
from collections.abc import MutableMapping
from typing import Any

import pytest

from secure import BadSecureConfig
from secure.bucket import RateLimitMiddleware, TokenBucket, caller

pytestmark = pytest.mark.req("R-M10")


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def test_the_bucket_allows_the_burst_then_refills_at_the_rate() -> None:
    clock = Clock()
    bucket = TokenBucket(rate_per_s=1.0, burst=3, monotonic=clock)
    assert [bucket.take("a") for _ in range(4)] == [True, True, True, False]
    assert bucket.wait_s("a") == 1
    assert bucket.take("b") is True
    clock.now = 1.0
    assert bucket.take("a") is True
    assert bucket.take("a") is False
    clock.now = 100.0
    assert [bucket.take("a") for _ in range(4)] == [True, True, True, False]


def test_the_bucket_keeps_a_bounded_number_of_callers() -> None:
    bucket = TokenBucket(rate_per_s=1.0, burst=1, monotonic=Clock())
    for number in range(2000):
        bucket.take(f"c{number}")
    assert len(bucket._callers) <= 1024


@pytest.mark.parametrize(("rate", "burst"), [(0.0, 1), (-1.0, 1), (1.0, 0)])
def test_a_bad_bucket_is_refused_at_build(rate: float, burst: int) -> None:
    with pytest.raises(BadSecureConfig):
        TokenBucket(rate, burst)


@pytest.mark.parametrize(
    ("scope", "expected"),
    [
        ({"state": {"claims": {"sub": "u-1"}}, "client": ("127.0.0.1", 1)}, "sub:u-1"),
        ({"client": ("127.0.0.1", 1)}, "addr:127.0.0.1"),
        ({}, "unknown"),
    ],
)
def test_the_caller_is_the_token_subject_or_the_address(scope: dict[str, Any], expected: str) -> None:
    assert caller(scope) == expected


def test_the_middleware_gives_429_with_a_code_after_the_burst() -> None:
    reasons: list[str] = []
    passed: list[str] = []

    async def app(scope: MutableMapping[str, Any], receive: Any, send: Any) -> None:
        passed.append(scope["path"])

    async def call(path: str) -> list[dict[str, Any]]:
        sent: list[dict[str, Any]] = []

        async def receive() -> dict[str, Any]:
            return {"type": "http.request"}

        async def send(message: MutableMapping[str, Any]) -> None:
            sent.append(dict(message))

        await middleware({"type": "http", "path": path, "client": ("127.0.0.1", 1)}, receive, send)
        return sent

    middleware = RateLimitMiddleware(app, TokenBucket(1.0, 1, Clock()), reasons.append, frozenset({"/health"}))
    assert asyncio.run(call("/v1/check")) == []
    sent = asyncio.run(call("/v1/check"))
    assert sent[0]["status"] == 429
    assert (b"retry-after", b"1") in sent[0]["headers"]
    assert sent[1]["body"] == b'{"error_code":"rate_limited"}'
    assert asyncio.run(call("/health")) == []
    assert passed == ["/v1/check", "/health"]
    assert reasons == ["rate_limited"]
