import json
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from config import ModelEntry, ModelsConfig, Route, load_models
from gateway import Gateway, GatewayFailed, GatewayRefused, GatewayTimeout, ModelClient, PiiRefusedError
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
