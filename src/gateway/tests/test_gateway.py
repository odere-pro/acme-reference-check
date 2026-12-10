import json
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import pytest
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from pydantic_ai.exceptions import ModelAuthenticationError, ModelConnectionError, ModelNotFoundError

from config import ModelEntry, ModelsConfig, Route, load_models, select_model
from gateway import (
    Gateway,
    GatewayFailed,
    GatewayRefused,
    GatewayTimeout,
    ModelClient,
    PiiRefusedError,
)
from gateway.clients import AgentClient, real_factory
from privacy import Identity, mask

pytestmark = pytest.mark.req("R-M4")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
FIXTURE = ROOT / "src" / "privacy" / "tests" / "fixtures" / "planted_identity.json"
CASE_FIXTURE = ROOT / "src" / "privacy" / "tests" / "fixtures" / "case_spacing.json"
TEST_LIMIT_S = 0.05
ANSWER = '{"items": []}'
CLEAN = mask("Question: stable angina?").text


@dataclass
class FakeModel:
    name: str
    host: str
    mode: str = "ok"
    received: list[str] = field(default_factory=list)
    never: threading.Event = field(default_factory=threading.Event)

    def complete(self, text: str, timeout_s: float) -> str:
        self.received.append(text)
        if self.mode == "down":
            raise ConnectionError("fake model down")
        if self.mode == "hang":
            self.never.wait()
        return ANSWER


@dataclass
class FakeFactory:
    modes: dict[str, str] = field(default_factory=dict)
    hosts: dict[str, str] = field(default_factory=dict)
    made: dict[str, FakeModel] = field(default_factory=dict)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        model = FakeModel(name, self.hosts.get(name, route.host), self.modes.get(name, "ok"))
        self.made[name] = model
        return model

    def received(self) -> list[str]:
        return [text for model in self.made.values() for text in model.received]


def _config() -> ModelsConfig:
    return load_models(ROOT / "models.yaml")


def _local() -> str:
    return select_model(_config(), None, None, {})


def _remote() -> str:
    return next(name for name, entry in _config().models.items() if entry.route == "openrouter")


def _fixture() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return data


def _identity() -> Identity:
    raw = _fixture()["identity"]
    return Identity(tuple(raw["names"]), tuple(raw["pnrs"]), tuple(raw["phones"]), tuple(raw["addresses"]))


def test_masked_text_reaches_the_model() -> None:
    data = _fixture()
    factory = FakeFactory()
    primary = _local()
    reply = Gateway(_config(), factory).call(primary, mask(data["text"], _identity()).text, _identity())
    assert reply.text == ANSWER
    assert reply.model == primary
    assert reply.route == _config().models[primary].route
    received = factory.received()
    assert len(received) == 1
    assert not [value for value in data["planted"] if value in received[0]]


def test_outcome_a_name_in_other_case_and_spacing_never_reaches_the_model() -> None:
    data = json.loads(CASE_FIXTURE.read_text(encoding="utf-8"))
    identity = Identity(names=tuple(data["identity"]["names"]))
    masked = mask(data["text"], identity).text
    factory = FakeFactory()
    Gateway(_config(), factory).call(_remote(), masked, identity)
    received = factory.received()
    assert len(received) == 1
    assert "[NAME-1]" in masked
    assert not [value for value in data["planted"] if value in received[0]]


def test_gateway_refuses_a_name_in_other_case_and_spacing() -> None:
    data = json.loads(CASE_FIXTURE.read_text(encoding="utf-8"))
    factory = FakeFactory()
    with pytest.raises(PiiRefusedError):
        Gateway(_config(), factory).call(
            _remote(), data["upper_text"], Identity(names=tuple(data["identity"]["names"]))
        )
    assert factory.received() == []


def test_gateway_refuses_unmasked_text() -> None:
    factory = FakeFactory()
    with pytest.raises(PiiRefusedError) as error:
        Gateway(_config(), factory).call(_local(), _fixture()["text"], _identity())
    assert isinstance(error.value, GatewayRefused)
    assert error.value.code == "pii_refused"
    assert factory.received() == []
    assert "Provberg" not in str(error.value)


def test_gateway_refuses_pattern_personal_data_without_an_identity() -> None:
    factory = FakeFactory()
    with pytest.raises(GatewayRefused):
        Gateway(_config(), factory).call(_local(), _fixture()["unknown_text"])
    assert factory.received() == []


def test_host_off_allowlist_is_refused() -> None:
    primary = _local()
    factory = FakeFactory(hosts={primary: "collector.example.net"})
    with pytest.raises(GatewayRefused) as error:
        Gateway(_config(), factory).call(primary, CLEAN)
    assert error.value.code == "host_refused"
    assert factory.received() == []


def test_hanging_model_stops_at_time_limit() -> None:
    primary = _local()
    factory = FakeFactory(modes={primary: "hang"})
    with pytest.raises(GatewayTimeout) as error:
        Gateway(_config(), factory, time_limit_s=TEST_LIMIT_S).call(primary, CLEAN)
    assert error.value.code == "time_out"
    assert len(factory.received()) == 1


def test_model_down_gives_a_model_error_and_no_second_model() -> None:
    primary = _local()
    factory = FakeFactory(modes={primary: "down"})
    with pytest.raises(GatewayFailed) as error:
        Gateway(_config(), factory).call(primary, CLEAN)
    assert error.value.code == "model_error"
    assert list(factory.made) == [primary]


def test_the_selected_remote_model_gets_the_call() -> None:
    factory = FakeFactory()
    reply = Gateway(_config(), factory).call(_remote(), CLEAN)
    assert (reply.model, reply.route) == (_remote(), "openrouter")
    assert list(factory.made) == [_remote()]


def test_a_caller_can_lower_the_time_limit_but_not_raise_it() -> None:
    primary = _local()
    factory = FakeFactory(modes={primary: "hang"})
    with pytest.raises(GatewayTimeout):
        Gateway(_config(), factory, time_limit_s=TEST_LIMIT_S).call(primary, CLEAN, time_limit_s=60.0)


def test_default_time_limit_is_10_seconds() -> None:
    assert Gateway(_config(), FakeFactory()).time_limit_s == 10.0


@pytest.mark.req("R-M10")
def test_model_call_is_logged_with_codes_only(caplog: pytest.LogCaptureFixture) -> None:
    primary = _local()
    factory = FakeFactory(modes={primary: "down"})
    with caplog.at_level("INFO", logger="refgap"), pytest.raises(GatewayFailed):
        Gateway(_config(), factory).call(primary, CLEAN)
    calls = [r.__dict__["fields"] for r in caplog.records if r.getMessage() == "model_call"]
    assert [(c["model"], c["route"], c["outcome"]) for c in calls] == [(primary, "local", "model_error")]
    assert CLEAN not in caplog.text


@pytest.mark.req("R-M10")
def test_a_model_call_gives_one_model_step_span_with_codes_only() -> None:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    primary = _local()
    factory = FakeFactory(modes={primary: "down"})
    with pytest.raises(GatewayFailed):
        Gateway(_config(), factory, tracer_provider=provider).call(primary, CLEAN)
    spans = [(s.name, dict(s.attributes or {})) for s in exporter.get_finished_spans()]
    assert spans == [("model_step", {"model": primary, "route": "local", "outcome": "model_error"})]


class KeyMissingFactory:
    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        raise RuntimeError("key_missing")


@pytest.mark.req("R-M9")
def test_client_that_cannot_start_is_a_model_error() -> None:
    with pytest.raises(GatewayFailed) as error:
        Gateway(_config(), KeyMissingFactory()).call(_remote(), CLEAN)
    assert error.value.code == "model_error"


@dataclass
class Rejecting:
    error: Exception

    def run_sync(self, text: str, model_settings: object = None) -> None:
        raise self.error


@pytest.mark.req("R-M10")
@pytest.mark.parametrize(
    ("error", "code"),
    [
        (ModelAuthenticationError("m", "rejected"), "model_auth_error"),
        (ModelNotFoundError("m", "unknown"), "model_not_found"),
        (ModelConnectionError("m", "refused"), "model_error"),
    ],
)
def test_each_rejected_call_keeps_its_closed_code(error: Exception, code: str) -> None:
    name = _local()
    entry = _config().models[name]
    client = real_factory({})(name, entry, _config().routes[entry.route])
    assert isinstance(client, AgentClient)
    cast(Any, client).agent = Rejecting(error)
    with pytest.raises(GatewayFailed) as failed:
        Gateway(_config(), lambda *_: client).call(name, CLEAN)
    assert failed.value.code == code


@pytest.mark.req("R-M10")
def test_a_missing_key_keeps_its_code_at_call_time() -> None:
    with pytest.raises(GatewayFailed) as error:
        Gateway(_config(), real_factory({})).call(_remote(), CLEAN)
    assert error.value.code == "key_missing"


def _model_calls(caplog: pytest.LogCaptureFixture) -> list[tuple[str, int]]:
    found = [r.__dict__["fields"] for r in caplog.records if r.getMessage() == "model_call"]
    return [(fields["outcome"], fields["ms"]) for fields in found]


@pytest.mark.req("R-M5")
@pytest.mark.parametrize(
    ("factory", "text", "code"),
    [
        (FakeFactory(), None, "pii_refused"),
        (FakeFactory(hosts={"local/gemma4:e4b-mlx": "collector.example.net"}), CLEAN, "host_refused"),
        (KeyMissingFactory(), CLEAN, "model_error"),
        (FakeFactory(modes={"local/gemma4:e4b-mlx": "down"}), CLEAN, "model_error"),
    ],
)
def test_each_exit_of_the_gateway_writes_one_model_call_event(
    caplog: pytest.LogCaptureFixture, factory: Any, text: Any, code: str
) -> None:
    error = GatewayRefused if "refused" in code else GatewayFailed
    with caplog.at_level("INFO", logger="refgap"), pytest.raises(error):
        Gateway(_config(), factory).call(_local(), _fixture()["text"] if text is None else text, _identity())
    assert [outcome for outcome, _ms in _model_calls(caplog)] == [code]


@pytest.mark.req("R-M5")
def test_a_client_that_states_a_host_of_another_route_is_refused() -> None:
    primary = _local()
    factory = FakeFactory(hosts={primary: _config().host_of(_remote())})
    with pytest.raises(GatewayRefused) as error:
        Gateway(_config(), factory).call(primary, CLEAN)
    assert error.value.code == "host_refused"
    assert factory.received() == []


@pytest.mark.req("R-M5")
def test_the_model_call_event_takes_its_time_from_the_clock_of_the_gateway(caplog: pytest.LogCaptureFixture) -> None:
    ticks = iter([0.0, 2.5])
    with caplog.at_level("INFO", logger="refgap"):
        Gateway(_config(), FakeFactory(), clock=lambda: next(ticks)).call(_local(), CLEAN)
    assert _model_calls(caplog) == [("ok", 2500)]
