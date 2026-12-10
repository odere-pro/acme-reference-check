import json
from dataclasses import dataclass
from pathlib import Path

import pytest

from config import ModelEntry, Route, Settings, load_models, resolve
from config.files import load_prompt, load_rules
from gateway import ClientFactory, ModelClient
from pipeline import NO_MODEL, Deps, Output, run_check

pytestmark = pytest.mark.req("R-M8")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
BUNDLE = ROOT / "data" / "synthetic" / "bundle-01.json"
NAMES = ["clinical_question", "current_medication", "ecg", "recent_labs"]


@dataclass
class Fake:
    host: str

    def complete(self, text: str, timeout_s: float) -> str:
        items = [{"element": name, "status": "missing", "quote": None} for name in NAMES]
        return json.dumps({"items": items})


def _deps(factory: ClientFactory) -> Deps:
    config = load_models()
    return Deps(factory, config, load_rules(), load_prompt(), resolve(config, Settings()))


class FakeFactory:
    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Fake(route.host)


def test_outcome_check_returns_the_output_contract_for_one_bundle() -> None:
    checked = run_check(BUNDLE, _deps(FakeFactory()))
    parsed = Output.model_validate(checked.output.model_dump())
    assert [f.element for f in parsed.findings] == NAMES
    assert parsed.degraded is False
    assert checked.failure is None
    assert checked.route != NO_MODEL


@dataclass
class OffTopic:
    host: str

    def complete(self, text: str, timeout_s: float) -> str:
        items = [{"element": name, "status": "missing", "quote": None} for name in NAMES]
        items[2] = {"element": "ecg", "status": "present", "quote": "Shortness of breath on stairs"}
        return json.dumps({"items": items})


class OffTopicFactory:
    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return OffTopic(route.host)


@pytest.mark.req("R-M12")
def test_outcome_ecg_quote_without_an_ecg_term_is_unclear() -> None:
    checked = run_check(BUNDLE, _deps(OffTopicFactory()))
    ecg = next(f for f in checked.output.findings if f.element == "ecg")
    assert (ecg.status, ecg.evidence, ecg.source) == ("unclear", None, "ai")


@dataclass
class GoodOnThird:
    host: str
    calls: list[str]

    def complete(self, text: str, timeout_s: float) -> str:
        self.calls.append(text)
        return Fake(self.host).complete(text, timeout_s) if len(self.calls) == 3 else "not json"


@dataclass
class GoodOnThirdFactory:
    calls: list[str]

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return GoodOnThird(route.host, self.calls)


@pytest.mark.req("R-M10")
def test_outcome_a_bad_schema_gets_2_retries_on_the_same_model() -> None:
    calls: list[str] = []
    checked = run_check(BUNDLE, _deps(GoodOnThirdFactory(calls)))
    assert (len(calls), checked.output.degraded, checked.failure) == (3, False, None)
