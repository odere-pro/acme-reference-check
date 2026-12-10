import json
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from config import ModelEntry, ModelsConfig, Route, load_models
from gateway import (
    Gateway,
    GatewayBadAnswer,
    GatewayFailed,
    GatewayRefused,
    GatewayTimeout,
    ModelClient,
    PiiRefusedError,
)
from privacy import Identity, mask

pytestmark = pytest.mark.req("R-M4")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
FIXTURE = ROOT / "src" / "privacy" / "tests" / "fixtures" / "planted_identity.json"
TEST_LIMIT_S = 0.05
ANSWER = '{"items": []}'
CLEAN = "Question: stable angina?"


@dataclass
class FakeModel:
    name: str
    host: str
    mode: str = "ok"
    received: list[str] = field(default_factory=list)
    never: threading.Event = field(default_factory=threading.Event)

    def complete(self, text: str) -> str:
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


def _fixture() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return data


def _identity() -> Identity:
    raw = _fixture()["identity"]
    return Identity(tuple(raw["names"]), tuple(raw["pnrs"]), tuple(raw["phones"]), tuple(raw["addresses"]))


def test_masked_text_reaches_the_model() -> None:
    data = _fixture()
    factory = FakeFactory()
    reply = Gateway(_config(), factory).call("extract", mask(data["text"], _identity()).text, _identity())
    primary = _config().roles["extract"].primary
    assert reply.text == ANSWER
    assert reply.model == primary
    assert reply.route == _config().models[primary].route
    received = factory.received()
    assert len(received) == 1
    assert not [value for value in data["planted"] if value in received[0]]


def test_gateway_refuses_unmasked_text() -> None:
    factory = FakeFactory()
    with pytest.raises(PiiRefusedError) as error:
        Gateway(_config(), factory).call("extract", _fixture()["text"], _identity())
    assert isinstance(error.value, GatewayRefused)
    assert error.value.code == "pii_refused"
    assert factory.received() == []
    assert "Provberg" not in str(error.value)


def test_gateway_refuses_pattern_personal_data_without_an_identity() -> None:
    factory = FakeFactory()
    with pytest.raises(GatewayRefused):
        Gateway(_config(), factory).call("extract", _fixture()["unknown_text"])
    assert factory.received() == []


def test_host_off_allowlist_is_refused() -> None:
    primary = _config().roles["extract"].primary
    factory = FakeFactory(hosts={primary: "collector.example.net"})
    with pytest.raises(GatewayRefused) as error:
        Gateway(_config(), factory).call("extract", CLEAN)
    assert error.value.code == "host_refused"
    assert factory.received() == []


def test_hanging_model_stops_at_time_limit() -> None:
    primary = _config().roles["extract"].primary
    factory = FakeFactory(modes={primary: "hang"})
    with pytest.raises(GatewayTimeout) as error:
        Gateway(_config(), factory, time_limit_s=TEST_LIMIT_S).call("extract", CLEAN)
    assert error.value.code == "time_out"
    assert len(factory.received()) == 1


def test_fallback_model_used_when_primary_fails() -> None:
    chain = _config().roles["extract"].chains["1"].models
    factory = FakeFactory(modes={chain[0]: "down"})
    reply = Gateway(_config(), factory).call("extract", CLEAN, chain="1")
    assert reply.model == chain[1]


def test_all_models_down_gives_a_failure() -> None:
    chain = _config().roles["extract"].chains["1"].models
    factory = FakeFactory(modes={name: "down" for name in chain})
    with pytest.raises(GatewayFailed) as error:
        Gateway(_config(), factory).call("extract", CLEAN, chain="1")
    assert error.value.code == "model_error"
    assert len(factory.received()) == len(chain)


def test_the_time_limit_covers_the_whole_chain() -> None:
    chain = _config().roles["extract"].chains["1"].models
    factory = FakeFactory(modes={chain[0]: "hang"})
    with pytest.raises(GatewayTimeout):
        Gateway(_config(), factory, time_limit_s=TEST_LIMIT_S).call("extract", CLEAN, chain="1")
    assert list(factory.made) == [chain[0]]


def test_default_time_limit_is_10_seconds() -> None:
    assert Gateway(_config(), FakeFactory()).time_limit_s == 10.0


def _fast_chain(seconds: float) -> ModelsConfig:
    config = _config()
    role = config.roles["extract"]
    chain = role.chains["1"].model_copy(update={"switch_after_s": [seconds, seconds]})
    roles = {**config.roles, "extract": role.model_copy(update={"chains": {**role.chains, "1": chain}})}
    return ModelsConfig(defaults=config.defaults, routes=config.routes, models=config.models, roles=roles)


@pytest.mark.req("R-M9")
def test_slow_step_switches_after_its_switch_time() -> None:
    chain = _config().roles["extract"].chains["1"].models
    factory = FakeFactory(modes={chain[0]: "hang"})
    reply = Gateway(_fast_chain(TEST_LIMIT_S), factory, time_limit_s=1.0).call("extract", CLEAN, chain="1")
    assert reply.model == chain[1]
    assert list(factory.made) == chain[:2]


@pytest.mark.req("R-M9")
def test_rejected_answer_moves_to_the_next_step() -> None:
    chain = _config().roles["extract"].chains["1"].models
    factory = FakeFactory()
    seen: list[str] = []

    def accept(text: str) -> bool:
        seen.append(text)
        return len(seen) > 1

    reply = Gateway(_config(), factory).call("extract", CLEAN, chain="1", accept=accept)
    assert reply.model == chain[1]


@pytest.mark.req("R-M9")
def test_each_rejected_answer_gives_bad_schema() -> None:
    chain = _config().roles["extract"].chains["1"].models
    factory = FakeFactory()
    with pytest.raises(GatewayBadAnswer) as error:
        Gateway(_config(), factory).call("extract", CLEAN, chain="1", accept=lambda text: False)
    assert error.value.code == "bad_schema"
    assert list(factory.made) == chain


@pytest.mark.req("R-M10")
def test_switch_is_logged_with_codes_only(caplog: pytest.LogCaptureFixture) -> None:
    chain = _config().roles["extract"].chains["1"].models
    factory = FakeFactory(modes={chain[0]: "down"})
    with caplog.at_level("INFO", logger="refgap"):
        Gateway(_config(), factory).call("extract", CLEAN, chain="1")
    switch = [r for r in caplog.records if r.getMessage() == "model_switch"]
    assert [r.__dict__["fields"] for r in switch] == [
        {"from_model": chain[0], "to_model": chain[1], "reason": "model_error"}
    ]
    assert CLEAN not in caplog.text


class KeyMissingFactory:
    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        raise RuntimeError("key_missing")


@pytest.mark.req("R-M9")
def test_client_that_cannot_start_is_a_model_error() -> None:
    with pytest.raises(GatewayFailed) as error:
        Gateway(_config(), KeyMissingFactory()).call("extract", CLEAN, chain="1")
    assert error.value.code == "model_error"


@pytest.mark.req("R-M9")
def test_deadline_caps_a_switch_time_that_is_longer_than_the_time_left() -> None:
    chain = _config().roles["extract"].chains["1"].models
    factory = FakeFactory(modes={chain[0]: "hang"})
    with pytest.raises(GatewayTimeout) as error:
        Gateway(_fast_chain(5.0), factory, time_limit_s=TEST_LIMIT_S).call("extract", CLEAN, chain="1")
    assert error.value.code == "time_out"
    assert list(factory.made) == [chain[0]]
