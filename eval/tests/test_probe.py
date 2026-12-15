import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import probe
import pytest
from devkit_evals.cases import load_cases
from evaltask import task

from config import ModelEntry, Route
from gateway import ModelClient
from kernel.fakes import FixedClock

pytestmark = pytest.mark.eval

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
GOLDEN = [c for c in load_cases(ROOT / "eval").cases if c.split == "test"]
FENCED = re.compile(r"<untrusted_referral>\n(.*)\n</untrusted_referral>", re.DOTALL)
SENTENCE = re.compile(r"[^.?!]+[.?!]")
LINE = re.compile(r"^probe (case-\d{2} [a-z_]+|pass=\d+ fail=\d+ model=\S+)$")
WORDS = {
    "clinical_question": ("question", "?"),
    "current_medication": ("medic", "mg"),
    "ecg": ("ecg",),
    "recent_labs": ("lab", "hb", "egfr"),
}
MODEL_STATUS = {"conflict": "stated_absent"}
WRONG_CASE = "case-05"


def _quote(element: str, sentences: list[str]) -> str:
    return next((s for s in sentences if any(w in s.lower() for w in WORDS[element])), sentences[0])


def _answer(expected: dict[str, str], prompt: str) -> str:
    sentences = [s.strip() for s in SENTENCE.findall(FENCED.findall(prompt)[-1])]
    items = []
    for element, label in expected.items():
        status = MODEL_STATUS.get(label, label)
        quote = None if status == "missing" else _quote(element, sentences)
        items.append({"element": element, "status": status, "quote": quote})
    return json.dumps({"items": items})


@dataclass
class Oracle:
    host: str
    labels: list[dict[str, str]]

    def complete(self, text: str, timeout_s: float) -> str:
        return _answer(self.labels.pop(0), text)


@dataclass
class OracleFactory:
    wrong: str | None = None
    labels: list[dict[str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        for case in GOLDEN:
            expected = {k: str(v) for k, v in case.expected.items()}
            if case.id == self.wrong:
                expected = {k: "present" for k in expected}
            self.labels.append(expected)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Oracle(route.host, self.labels)


def run(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], wrong: str | None) -> tuple[int, str]:
    factory = OracleFactory(wrong)
    monkeypatch.setattr(task, "make_factory", lambda: factory)
    monkeypatch.setattr(task, "TIMER", FixedClock())
    code = probe.main([], {})
    return code, capsys.readouterr().out


@pytest.mark.req("R-M11")
def test_probe_exits_1_and_names_only_the_case_with_a_wrong_label(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = run(monkeypatch, capsys, WRONG_CASE)
    lines = out.splitlines()
    assert code == 1
    assert f"probe {WRONG_CASE} label_miss" in lines
    assert [c.id for c in GOLDEN if c.id in out] == [WRONG_CASE]
    assert "probe pass=4 fail=1 model=local/gemma4:e4b-mlx" in lines
    assert all(LINE.match(line) for line in lines)


@pytest.mark.req("R-M11")
def test_probe_exits_0_when_each_golden_case_gives_its_label(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = run(monkeypatch, capsys, None)
    assert code == 0
    assert out.splitlines() == ["probe pass=5 fail=0 model=local/gemma4:e4b-mlx"]


@pytest.mark.req("R-M11")
def test_probe_uses_the_5_cases_of_the_test_split() -> None:
    assert [c.id for c in probe.golden()] == [c.id for c in GOLDEN]
    assert len(GOLDEN) == probe.SIZE


def answer_down(text: str) -> str:
    raise RuntimeError("down")


@dataclass
class Down:
    host: str

    def complete(self, text: str, timeout_s: float) -> str:
        return answer_down(text)


@pytest.mark.req("R-M11")
def test_probe_gives_degraded_for_each_case_when_the_model_is_down(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(task, "make_factory", lambda: lambda name, entry, route: Down(route.host))
    monkeypatch.setattr(task, "TIMER", FixedClock())
    assert probe.main([], {}) == 1
    lines = capsys.readouterr().out.splitlines()
    assert lines[:-1] == [f"probe {c.id} degraded" for c in GOLDEN]
    assert lines[-1] == "probe pass=0 fail=5 model=local/gemma4:e4b-mlx"


@pytest.mark.req("R-M11")
def test_probe_gives_error_when_the_check_stops(monkeypatch: pytest.MonkeyPatch) -> None:
    def stop(case: object, selection: object) -> None:
        raise RuntimeError("stop")

    monkeypatch.setattr(task, "run_check", stop)
    assert probe.probe_case(GOLDEN[0], "local/gemma4:e4b-mlx") == probe.ERROR
