import json
from pathlib import Path
from typing import Any

import httpx
import pytest

from config import ModelEntry, Route, load_models
from gateway.clients import AgentClient
from kernel import Code

pytestmark = pytest.mark.req("R-S2")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
TEST_KEYS = {"ROUTER_API_KEY": "test-key-not-real"}
REPLY = {
    "id": "gen-1",
    "object": "chat.completion",
    "created": 0,
    "model": "fake/model",
    "provider": "fake-provider",
    "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "ok"}}],
    "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
}


def _remote() -> tuple[ModelEntry, Route]:
    config = load_models(ROOT / "models.yaml")
    entry = next(entry for entry in config.models.values() if entry.route == "openrouter")
    return entry, config.routes["openrouter"]


def _sent(entry: ModelEntry, route: Route) -> tuple[dict[str, Any], str]:
    seen: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=REPLY)

    http = httpx.AsyncClient(transport=httpx.MockTransport(answer))
    assert AgentClient(entry, route, TEST_KEYS, http_client=http).complete("Question: stable angina?", 1.0).text == "ok"
    body: dict[str, Any] = json.loads(seen[0].content)
    return body, seen[0].url.host


def test_openrouter_request_holds_the_retention_settings() -> None:
    entry, route = _remote()
    body, _ = _sent(entry, route)
    assert body["provider"]["data_collection"] == "deny"
    assert body["provider"]["zdr"] is True
    assert body["provider"]["allow_fallbacks"] is False
    assert entry.provider is not None
    assert body["provider"]["order"] == entry.provider["order"]


def test_a_model_cannot_loosen_the_route_settings() -> None:
    entry, route = _remote()
    loose = entry.model_copy(update={"provider": {"data_collection": "allow", "zdr": False}})
    body, _ = _sent(loose, route)
    assert body["provider"]["data_collection"] == "deny"
    assert body["provider"]["zdr"] is True


def test_client_host_is_the_real_endpoint() -> None:
    entry, route = _remote()
    other = route.model_copy(update={"base_url": "https://router.test/api/v1"})
    client = AgentClient(entry, other, TEST_KEYS)
    _, host = _sent(entry, other)
    assert client.host == host == "router.test"


@pytest.mark.parametrize("kind", ["ollama", "openai_compatible"])
def test_provider_settings_on_a_route_that_cannot_send_them_are_refused(kind: str) -> None:
    entry, route = _remote()
    other = route.model_copy(update={"kind": kind})
    with pytest.raises(RuntimeError, match=Code.BAD_CONFIG.value):
        AgentClient(entry, other, TEST_KEYS)


def test_openrouter_request_holds_the_reasoning_setting_of_the_model() -> None:
    entry, route = _remote()
    body, _ = _sent(entry, route)
    assert body["reasoning"] == entry.settings["openrouter_reasoning"]
