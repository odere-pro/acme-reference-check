import warnings
from dataclasses import dataclass
from pathlib import Path

import httpx
import pytest

from config import ModelEntry, ModelsConfig, Route, load_models, select_model
from gateway import Completion, Gateway, ModelClient
from gateway.clients import AgentClient
from privacy import mask

pytestmark = pytest.mark.req("R-S2")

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
    "usage": {"prompt_tokens": 120, "completion_tokens": 30, "total_tokens": 150},
}


@dataclass
class CountingModel:
    host: str

    def complete(self, text: str, timeout_s: float) -> Completion:
        return Completion("{}", in_tokens=120, out_tokens=30)


@dataclass
class PlainModel:
    host: str

    def complete(self, text: str, timeout_s: float) -> str:
        return "{}"


def _config() -> ModelsConfig:
    return load_models(ROOT / "models.yaml")


def _call(
    model: type[CountingModel] | type[PlainModel], caplog: pytest.LogCaptureFixture
) -> tuple[int, int, dict[str, object]]:
    config = _config()

    def factory(name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return model(route.host)

    with caplog.at_level("INFO", logger="refgap"):
        reply = Gateway(config, factory).call(select_model(config, None, None, {}), CLEAN)
    calls = [r.__dict__["fields"] for r in caplog.records if r.getMessage() == "model_call"]
    assert len(calls) == 1
    return reply.in_tokens, reply.out_tokens, calls[0]


def test_the_model_call_event_holds_the_token_counts(caplog: pytest.LogCaptureFixture) -> None:
    in_tokens, out_tokens, fields = _call(CountingModel, caplog)
    assert (in_tokens, out_tokens) == (120, 30)
    assert fields["in_tokens"] == 120
    assert fields["out_tokens"] == 30
    assert CLEAN not in caplog.text


def test_a_client_without_counts_gives_zero_tokens(caplog: pytest.LogCaptureFixture) -> None:
    in_tokens, out_tokens, fields = _call(PlainModel, caplog)
    assert (in_tokens, out_tokens) == (0, 0)
    assert (fields["in_tokens"], fields["out_tokens"]) == (0, 0)


def _completion() -> Completion | str:
    config = _config()
    entry = next(entry for entry in config.models.values() if entry.route == "openrouter")
    http = httpx.AsyncClient(transport=httpx.MockTransport(lambda request: httpx.Response(200, json=REPLY)))
    return AgentClient(entry, config.routes["openrouter"], TEST_KEYS, http_client=http).complete("Question?", 1.0)


def test_the_agent_client_reads_the_usage_of_the_run() -> None:
    assert _completion() == Completion("ok", in_tokens=120, out_tokens=30)


def test_the_agent_client_reads_the_usage_without_a_deprecation_warning() -> None:
    with warnings.catch_warnings():
        warnings.filterwarnings("error", message=".*is a property, not a method.*")
        assert _completion() == Completion("ok", in_tokens=120, out_tokens=30)
