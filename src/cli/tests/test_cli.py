import json
import re
import subprocess
import sys
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from cli import Output, main
from config import ModelEntry, Route
from gateway import ModelClient

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
SYNTHETIC = ROOT / "data" / "synthetic"
NAMES = ["clinical_question", "current_medication", "ecg", "recent_labs"]
FENCED = re.compile(r"<untrusted_referral>\n(.*)\n</untrusted_referral>", re.DOTALL)
SENTENCE = re.compile(r"[^.?!]+[.?!]")


def _sentence(text: str, word: str) -> str | None:
    return next((s.strip() for s in SENTENCE.findall(text) if word in s), None)


def _item(element: str, status: str, quote: str | None) -> dict[str, Any]:
    return {"element": element, "status": status, "quote": quote}


def answer_ok(prompt: str) -> str:
    text = FENCED.findall(prompt)[-1]
    question, ecg = _sentence(text, "Question:"), _sentence(text, "ECG")
    meds, none = _sentence(text, "Medication:"), _sentence(text, "No regular medication")
    items = [
        _item("clinical_question", "present", question) if question else _item("clinical_question", "missing", None),
        _item("current_medication", "present", meds)
        if meds
        else _item("current_medication", "stated_absent", none)
        if none
        else _item("current_medication", "missing", None),
        _item("ecg", "stated_absent" if "not done" in (ecg or "") else "present", ecg)
        if ecg
        else _item("ecg", "missing", None),
        _item("recent_labs", "missing", None),
    ]
    return json.dumps({"items": items})


@dataclass
class Fake:
    host: str
    reply: Callable[[str], str]
    received: list[str] = field(default_factory=list)

    def complete(self, text: str) -> str:
        self.received.append(text)
        return self.reply(text)


@dataclass
class FakeFactory:
    reply: Callable[[str], str] = answer_ok
    made: list[Fake] = field(default_factory=list)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        model = Fake(route.host, self.reply)
        self.made.append(model)
        return model

    def received(self) -> list[str]:
        return [text for model in self.made for text in model.received]


def run(bundle: Path | str, factory: FakeFactory | None = None, *extra: str) -> tuple[int, dict[str, Any], FakeFactory]:
    factory = factory or FakeFactory()
    printed: list[str] = []
    code = main(["check", str(bundle), *extra], factory=factory, out=printed.append)
    return code, json.loads(printed[-1]), factory


def by_name(output: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {f["element"]: f for f in output["findings"]}


def bundle(number: int) -> Path:
    return SYNTHETIC / f"bundle-{number:02d}.json"


@pytest.mark.req("R-M8")
def test_outcome_output_matches_contract() -> None:
    code, output, _factory = run(bundle(1))
    assert code == 0
    parsed = Output.model_validate(output)
    assert [f.element for f in parsed.findings] == NAMES
    assert set(output) == {"request_id", "degraded", "findings", "versions"}
    assert set(output["findings"][0]) == {"element", "status", "evidence", "source", "ehr_hint"}
    assert output["versions"] == {"rules": "cardiology-v1", "prompt": "extract@v1", "model": "local/gemma4:e4b-mlx"}
    assert output["degraded"] is False


@pytest.mark.req("R-M8")
def test_each_finding_names_a_source() -> None:
    _code, output, _factory = run(bundle(1))
    found = by_name(output)
    assert found["clinical_question"]["source"] == "ai"
    assert found["clinical_question"]["evidence"] == "Question: stable angina?"
    assert found["recent_labs"]["source"] == "ehr"
    assert {f["source"] for f in output["findings"]} <= {"rule", "ehr", "ai"}


@pytest.mark.req("R-M8")
def test_output_refuses_an_unknown_field() -> None:
    _code, output, _factory = run(bundle(1))
    with pytest.raises(ValueError, match="extra"):
        Output.model_validate({**output, "advice": "x"})


@pytest.mark.req("R-M8")
def test_empty_referral_text_gives_missing_without_a_model_call(tmp_path: Path) -> None:
    data = json.loads(bundle(1).read_text(encoding="utf-8"))
    data["entry"][0]["resource"].pop("note")
    path = tmp_path / "empty.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    code, output, factory = run(path)
    assert code == 0
    assert by_name(output)["ecg"] == {
        "element": "ecg",
        "status": "missing",
        "evidence": None,
        "source": "rule",
        "ehr_hint": None,
    }
    assert output["versions"]["model"] == "none"
    assert factory.received() == []


@pytest.mark.req("R-M8")
def test_bad_bundle_exits_2_with_a_code(tmp_path: Path) -> None:
    code, output, factory = run(tmp_path / "absent.json")
    assert code == 2
    assert output == {"error_code": "bad_bundle"}
    assert factory.received() == []


@pytest.mark.req("R-M8")
def test_cli_runs_as_a_module_and_prints_usage() -> None:
    done = subprocess.run(
        [sys.executable, "-m", "cli", "--help"], capture_output=True, text=True, cwd=ROOT, check=False
    )
    assert done.returncode == 0
    assert "check" in done.stdout


@pytest.mark.req("R-M8")
def test_threads_are_not_left_waiting_after_a_check() -> None:
    before = threading.active_count()
    run(bundle(2))
    assert threading.active_count() <= before + 1
