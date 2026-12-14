import json
from dataclasses import dataclass, field
from pathlib import Path

import httpx
import pytest

from config import ModelEntry, ModelsConfig, Route, load_models, select_model
from gateway import Gateway, ModelClient
from gateway.clients import AgentClient
from privacy import mask

pytestmark = pytest.mark.req("R-M9")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
CLEAN = mask("Question: stable angina?").text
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


@dataclass
class RecordingModel:
    host: str
    timeouts: list[float] = field(default_factory=list)

    def complete(self, text: str, timeout_s: float) -> str:
        self.timeouts.append(timeout_s)
        return "{}"


@dataclass
class RecordingFactory:
    made: list[RecordingModel] = field(default_factory=list)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        model = RecordingModel(route.host)
        self.made.append(model)
        return model


def _config() -> ModelsConfig:
    return load_models(ROOT / "models.yaml")


def _timeout(gateway_limit_s: float, budget_s: float | None) -> float:
    factory = RecordingFactory()
    config = _config()
    Gateway(config, factory, time_limit_s=gateway_limit_s).call(
        select_model(config, None, None, {}), CLEAN, time_limit_s=budget_s
    )
    return factory.made[0].timeouts[0]


def test_a_budget_of_6_s_gives_the_model_call_6_s_or_less() -> None:
    assert 0 < _timeout(10.0, 6.0) <= 6.0


def test_half_a_second_left_gives_the_model_call_half_a_second_or_less() -> None:
    assert 0 < _timeout(10.0, 0.5) <= 0.5


def test_the_gateway_limit_caps_the_model_call() -> None:
    assert 0 < _timeout(10.0, None) <= 10.0


def _sent(timeout_s: float) -> httpx.Request:
    config = _config()
    entry = next(entry for entry in config.models.values() if entry.route == "openrouter")
    seen: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=REPLY)

    http = httpx.AsyncClient(transport=httpx.MockTransport(answer))
    client = AgentClient(entry, config.routes["openrouter"], TEST_KEYS, http_client=http)
    assert client.complete("Question: stable angina?", timeout_s).text == "ok"
    assert json.loads(seen[0].content)["model"] == entry.id
    return seen[0]


def test_the_agent_client_sends_the_timeout_with_the_request() -> None:
    request = _sent(0.5)
    assert request.extensions["timeout"]["read"] == 0.5
