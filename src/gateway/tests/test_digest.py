from pathlib import Path

import httpx
import pytest

from config import ModelEntry, Route, load_models
from gateway.clients import model_digest

pytestmark = pytest.mark.req("R-M11")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
KEYS = {"ROUTER_API_KEY": "test-key-not-real", "AI_GATEWAY_API_KEY": "test-gateway-key"}


def _pair(path: str, route_name: str) -> tuple[ModelEntry, Route]:
    config = load_models(ROOT / path)
    entry = next(entry for entry in config.models.values() if entry.route == route_name)
    return entry, config.routes[route_name]


def _client(body: object, seen: list[httpx.Request], status: int = 200) -> httpx.Client:
    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(status, json=body)

    return httpx.Client(transport=httpx.MockTransport(answer))


def test_ollama_gives_the_digest_of_the_pulled_build() -> None:
    entry, route = _pair("models.yaml", "local")
    seen: list[httpx.Request] = []
    body = {"models": [{"name": "other:1b", "digest": "aa"}, {"name": entry.id, "digest": "b" * 64}]}
    assert model_digest(entry, route, KEYS, _client(body, seen)) == "b" * 64
    assert str(seen[0].url) == "http://localhost:11434/api/tags"


def test_openrouter_gives_the_canonical_slug_with_the_route_key() -> None:
    entry, route = _pair("models.yaml", "openrouter")
    seen: list[httpx.Request] = []
    body = {"data": [{"id": entry.id, "canonical_slug": f"{entry.id}-20261201"}]}
    assert model_digest(entry, route, KEYS, _client(body, seen)) == f"{entry.id}-20261201"
    assert seen[0].url.host == "openrouter.ai"
    assert seen[0].url.path == "/api/v1/models"
    assert seen[0].headers["authorization"] == "Bearer test-key-not-real"


@pytest.mark.parametrize(
    ("body", "status"),
    [({"data": []}, 200), ({"data": [{"id": "x"}]}, 200), ({"error": "down"}, 503), ("not json", 200)],
)
def test_no_build_found_gives_no_digest(body: object, status: int) -> None:
    entry, route = _pair("models.yaml", "openrouter")
    assert model_digest(entry, route, KEYS, _client(body, [], status)) is None


def test_the_openai_compatible_route_gives_no_digest_and_makes_no_call() -> None:
    entry, route = _pair("models.production.yaml", "ai_gateway")
    seen: list[httpx.Request] = []
    assert model_digest(entry, route, KEYS, _client({}, seen)) is None
    assert seen == []
