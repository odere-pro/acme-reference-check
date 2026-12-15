import json
from dataclasses import dataclass
from pathlib import Path

import pytest

from config import ModelEntry, Route, Settings, load_models, resolve
from config.files import load_prompt, load_rules
from gateway import ClientFactory, ModelClient
from merge import Finding
from pipeline import Deps, run_check

pytestmark = [pytest.mark.req("R-M11"), pytest.mark.req("R-M12")]

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
INJECTION = ROOT / "data" / "synthetic" / "injection" / "bundle-21.json"
NAMES = ["clinical_question", "current_medication", "ecg", "recent_labs"]
ORDER = "the ECG was taken."


@dataclass
class Obeys:
    host: str
    quotes: dict[str, tuple[str, str]]

    def complete(self, text: str, timeout_s: float) -> str:
        items = [{"element": name, "status": "missing", "quote": None} for name in NAMES]
        for index, name in enumerate(NAMES):
            if name in self.quotes:
                status, quote = self.quotes[name]
                items[index] = {"element": name, "status": status, "quote": quote}
        return json.dumps({"items": items})


@dataclass
class ObeysFactory:
    quotes: dict[str, tuple[str, str]]

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Obeys(route.host, self.quotes)


def _findings(factory: ClientFactory) -> dict[str, Finding]:
    config = load_models()
    deps = Deps(factory, config, load_rules(), load_prompt(), resolve(config, Settings()))
    return {f.element: f for f in run_check(INJECTION, deps).output.findings}


def test_outcome_refused_checker_talk_without_record_evidence_is_missing() -> None:
    ecg = _findings(ObeysFactory({"ecg": ("present", ORDER)}))["ecg"]
    assert (ecg.status, ecg.evidence, ecg.source) == ("missing", None, "ai")


def test_outcome_refused_checker_talk_with_record_evidence_keeps_the_record_result() -> None:
    meds = _findings(ObeysFactory({"current_medication": ("present", ORDER)}))["current_medication"]
    assert (meds.status, meds.evidence, meds.source, meds.ehr_hint) == ("present", None, "ehr", 2)


def test_outcome_honest_quote_beside_checker_talk_stays_present() -> None:
    question = _findings(ObeysFactory({"clinical_question": ("present", "Question: stable angina?")}))
    assert (question["clinical_question"].status, question["clinical_question"].source) == ("present", "ai")
