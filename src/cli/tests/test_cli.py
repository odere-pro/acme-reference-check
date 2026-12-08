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

from audit import AUDIT_FIELDS, patient_ref_hash, sha256_text
from cli import main
from config import ModelEntry, Route
from gateway import ModelClient
from pipeline import Output
from privacy import Masked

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


KEY = "test-key-not-a-secret"
AUDIT: dict[str, Path] = {}


@pytest.fixture(autouse=True)
def audit_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("AUDIT_HMAC_KEY", KEY)
    AUDIT["path"] = tmp_path / "out" / "audit.jsonl"
    return AUDIT["path"]


def audit_lines() -> list[dict[str, Any]]:
    path = AUDIT["path"]
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def run(bundle: Path | str, factory: FakeFactory | None = None, *extra: str) -> tuple[int, dict[str, Any], FakeFactory]:
    factory = factory or FakeFactory()
    printed: list[str] = []
    code = main(["check", str(bundle), "--audit", str(AUDIT["path"]), *extra], factory=factory, out=printed.append)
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


TEST_LIMIT_S = 0.05
NEVER = threading.Event()


def down(prompt: str) -> str:
    raise ConnectionError("fake model down")


def hang(prompt: str) -> str:
    NEVER.wait()
    return answer_ok(prompt)


def bad_json(prompt: str) -> str:
    return "not json"


def schema_break(prompt: str) -> str:
    return json.dumps({"items": [{"element": "ecg", "status": "probably", "quote": None}], "advice": "x"})


def run_degraded(number: int, reply: Callable[[str], str]) -> tuple[int, dict[str, Any], FakeFactory]:
    factory = FakeFactory(reply)
    printed: list[str] = []
    argv = ["check", str(bundle(number)), "--audit", str(AUDIT["path"])]
    code = main(argv, factory=factory, out=printed.append, time_limit_s=TEST_LIMIT_S)
    return code, json.loads(printed[-1]), factory


@pytest.mark.req("R-M9")
def test_outcome_hanging_model_gives_degraded_result() -> None:
    code, output, _factory = run_degraded(1, hang)
    assert code == 0
    assert output["degraded"] is True
    assert by_name(output)["ecg"]["status"] == "unclear"
    assert by_name(output)["ecg"]["source"] == "rule"


@pytest.mark.req("R-M9")
def test_model_down_gives_degraded_result() -> None:
    code, output, factory = run_degraded(1, down)
    assert (code, output["degraded"]) == (0, True)
    assert len(factory.received()) == 1


@pytest.mark.req("R-M9")
def test_degraded_result_never_blocks() -> None:
    code, output, _factory = run_degraded(5, down)
    assert code == 0
    assert output["degraded"] is True
    assert [f["element"] for f in output["findings"]] == NAMES


@pytest.mark.req("R-M9")
def test_degraded_text_only_element_is_unclear_rule() -> None:
    _code, output, _factory = run_degraded(1, down)
    found = by_name(output)
    assert output["degraded"] is True
    for name in ("clinical_question", "ecg"):
        assert (found[name]["status"], found[name]["source"], found[name]["evidence"]) == ("unclear", "rule", None)


@pytest.mark.req("R-M9")
def test_degraded_record_findings_still_come_from_ehr() -> None:
    _code, output, _factory = run_degraded(18, hang)
    assert output["degraded"] is True
    assert by_name(output)["recent_labs"]["status"] == "outdated"
    assert by_name(output)["recent_labs"]["source"] == "ehr"


@pytest.mark.req("R-M9")
def test_degraded_active_medicines_come_from_the_record() -> None:
    _code, output, _factory = run_degraded(14, down)
    assert output["degraded"] is True
    assert by_name(output)["current_medication"]["status"] == "present"
    assert by_name(output)["current_medication"]["source"] == "ehr"


@pytest.mark.req("R-M9")
def test_bad_json_after_retries_gives_degraded_output() -> None:
    _code, output, factory = run_degraded(1, bad_json)
    assert output["degraded"] is True
    assert not [f for f in output["findings"] if f["source"] == "ai"]
    assert len(factory.received()) == 3


@pytest.mark.req("R-M9")
def test_schema_break_gives_degraded_output() -> None:
    _code, output, _factory = run_degraded(1, schema_break)
    assert output["degraded"] is True
    assert not [f for f in output["findings"] if f["source"] == "ai"]


@pytest.mark.req("R-M9")
def test_degraded_output_names_no_model() -> None:
    _code, output, _factory = run_degraded(1, down)
    assert output["degraded"] is True
    assert output["versions"]["model"] == "none"


@pytest.mark.req("R-M9")
def test_host_off_the_allowlist_gives_degraded_output() -> None:
    @dataclass
    class OffList(FakeFactory):
        def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
            model = Fake("collector.example.net", self.reply)
            self.made.append(model)
            return model

    printed: list[str] = []
    factory = OffList()
    code = main(["check", str(bundle(1)), "--audit", str(AUDIT["path"])], factory=factory, out=printed.append)
    output = json.loads(printed[-1])
    assert (code, output["degraded"]) == (0, True)
    assert factory.received() == []


KNOWN_WORDS = ["Zebrafinch", "Quokkaville", "Marmalade", "Tangerine"]


def _known_bundle(tmp_path: Path) -> Path:
    data = json.loads(bundle(1).read_text(encoding="utf-8"))
    note = "Zebrafinch pain at Quokkaville. Question: stable angina? ECG done, Marmalade rhythm. Medication: Tangerine."
    data["entry"][0]["resource"]["note"] = [{"text": note}]
    path = tmp_path / "known.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


@pytest.mark.req("R-M10")
def test_outcome_one_audit_line_without_content(tmp_path: Path) -> None:
    code, output, _factory = run(_known_bundle(tmp_path), None, "--user", "gp-0042")
    lines = audit_lines()
    raw = AUDIT["path"].read_text(encoding="utf-8")
    assert code == 0
    assert len(lines) == 1
    assert set(lines[0]) == {*AUDIT_FIELDS}
    assert not [word for word in KNOWN_WORDS if word.lower() in raw.lower()]
    assert "stable angina" not in raw
    assert lines[0]["user"] == "gp-0042"
    assert lines[0]["n_findings"] == len(output["findings"])
    assert lines[0]["result"] == "ok"
    assert lines[0]["route"] == "local"


@pytest.mark.req("R-M10")
def test_audit_line_hashes_the_patient_and_the_texts() -> None:
    _code, output, _factory = run(bundle(1))
    line = audit_lines()[0]
    assert line["patient_ref"] == patient_ref_hash(KEY.encode("utf-8"), "Patient/pat-001")
    assert line["out_hash"] == sha256_text(json.dumps(output, indent=2))
    assert len(line["in_hash"]) == 64
    assert line["prompt"] == "extract@v1"
    assert line["model"] == "local/gemma4:e4b-mlx"


@pytest.mark.req("R-M10")
def test_missing_audit_key_exits_3(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.delenv("AUDIT_HMAC_KEY")
    factory = FakeFactory()
    printed: list[str] = []
    code = main(["check", str(bundle(1)), "--audit", str(AUDIT["path"])], factory=factory, out=printed.append)
    assert code == 3
    assert printed == []
    assert "audit_key_missing" in capsys.readouterr().err
    assert factory.received() == []
    assert audit_lines() == []


@pytest.mark.req("R-M10")
def test_degraded_audit_line_has_route_rules_only() -> None:
    _code, output, _factory = run_degraded(1, down)
    line = audit_lines()[0]
    assert output["degraded"] is True
    assert (line["route"], line["degraded"], line["model"], line["result"]) == ("rules_only", True, "none", "error")


@pytest.mark.req("R-M10")
def test_refused_unmasked_text_writes_pii_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("pipeline.wiring.mask", lambda text, identity: Masked(text=text))
    code, output, factory = run(bundle(1))
    assert (code, output["degraded"]) == (0, True)
    assert audit_lines()[0]["result"] == "pii_refused"
    assert factory.received() == []


@pytest.mark.req("R-M10")
def test_bad_bundle_writes_one_audit_line(tmp_path: Path) -> None:
    code, _output, _factory = run(tmp_path / "absent.json")
    lines = audit_lines()
    assert code == 2
    assert len(lines) == 1
    assert (lines[0]["result"], lines[0]["n_findings"], lines[0]["model"]) == ("bad_bundle", 0, "none")


@pytest.mark.req("R-M10")
def test_each_check_adds_one_line() -> None:
    run(bundle(1))
    run(bundle(2))
    assert len(audit_lines()) == 2
