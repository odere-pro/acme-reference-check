import asyncio
import json
import re
import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from devkit_evals.calls import Traced
from devkit_evals.cases import Case, load_cases
from devkit_evals.notes import RunFacts
from devkit_evals.runner import CaseRun, Count, EvalReport, RunInfo, TaskResult
from devkit_evals.selection import Selection
from evaltask import notes, scorer, task

from cli.main import main as refgap
from config import ModelEntry, Route
from gateway import Completion, ModelClient
from kernel.fakes import FixedClock

pytestmark = pytest.mark.eval

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
CASES = {c.id: c for c in load_cases(ROOT / "eval").cases}
FENCED = re.compile(r"<untrusted_referral>\n(.*)\n</untrusted_referral>", re.DOTALL)
SENTENCE = re.compile(r"[^.?!]+[.?!]")
MODEL = "local/gemma4:e4b-mlx"
PRESENT = {"clinical_question": "present", "current_medication": "present", "ecg": "present", "recent_labs": "present"}


def _first_sentence(prompt: str) -> str:
    text = FENCED.findall(prompt)[-1]
    return str(SENTENCE.findall(text)[0]).strip()


def answer_with_quotes(prompt: str) -> str:
    good = _first_sentence(prompt)
    items = [
        {"element": "clinical_question", "status": "present", "quote": good},
        {"element": "current_medication", "status": "present", "quote": "a quote that is not in the text"},
        {"element": "ecg", "status": "missing", "quote": None},
        {"element": "recent_labs", "status": "missing", "quote": None},
    ]
    return json.dumps({"items": items})


def answer_bad(prompt: str) -> str:
    return "not json"


def answer_fails(prompt: str) -> str:
    raise RuntimeError("model down")


@dataclass
class Fake:
    host: str
    reply: Callable[[str], str]

    def complete(self, text: str, timeout_s: float) -> str:
        return self.reply(text)


@dataclass
class FakeFactory:
    reply: Callable[[str], str]

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Fake(route.host, self.reply)


def selection(model: str = MODEL) -> Selection:
    return Selection(None, (model,))


def run_with(monkeypatch: pytest.MonkeyPatch, reply: Callable[[str], str], case_id: str) -> Traced:
    monkeypatch.setattr(task, "make_factory", lambda: FakeFactory(reply))
    monkeypatch.setattr(task, "TIMER", FixedClock())
    result = asyncio.run(task.run_check(CASES[case_id], selection()))
    assert isinstance(result, Traced)
    return result


@pytest.mark.req("R-M11")
def test_task_returns_statuses_quotes_and_one_call(monkeypatch: pytest.MonkeyPatch) -> None:
    result = run_with(monkeypatch, answer_with_quotes, "case-01")
    output = result.output
    assert isinstance(output, dict)
    statuses = {f["element"]: f["status"] for f in output["output"]["findings"]}
    assert set(statuses) == set(PRESENT)
    assert output["output"]["degraded"] is False
    assert output["quotes_before"] == [1, 2]
    assert output["quotes_after"][0] == output["quotes_after"][1]
    assert statuses["current_medication"] in {"present", "unclear"}
    assert len(result.calls) == 1
    assert result.calls[0].model == MODEL
    assert result.calls[0].degraded is False
    assert result.calls[0].input_tokens == 0


@pytest.mark.req("R-M11")
def test_task_bad_answers_give_a_degraded_result(monkeypatch: pytest.MonkeyPatch) -> None:
    result = run_with(monkeypatch, answer_bad, "case-01")
    assert isinstance(result.output, dict)
    assert result.output["output"]["degraded"] is True
    assert result.output["quotes_before"] == [0, 0]
    assert len(result.calls) == 3


@pytest.mark.req("R-M11")
def test_task_model_error_is_a_degraded_call(monkeypatch: pytest.MonkeyPatch) -> None:
    result = run_with(monkeypatch, answer_fails, "case-01")
    assert isinstance(result.output, dict)
    assert result.output["output"]["degraded"] is True
    assert [c.degraded for c in result.calls] == [True, True, True]


@pytest.mark.req("R-M11")
def test_task_uses_the_selected_model(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[str] = []

    def factory() -> Callable[[str, ModelEntry, Route], ModelClient]:
        def make(name: str, entry: ModelEntry, route: Route) -> ModelClient:
            seen.append(entry.id)
            return Fake(route.host, answer_with_quotes)

        return make

    monkeypatch.setattr(task, "make_factory", factory)
    result = asyncio.run(task.run_check(CASES["case-01"], selection("openrouter/gemini-3.8-flash")))
    assert seen == ["google/gemini-3.8-flash"]
    assert result.calls[0].model == "openrouter/gemini-3.8-flash"


@pytest.mark.req("R-M11")
def test_task_refuses_a_chain_of_models() -> None:
    with pytest.raises(ValueError, match="one model"):
        asyncio.run(task.run_check(CASES["case-01"], Selection(1, (MODEL, "local/qwen3.5:4b"))))


@pytest.mark.req("R-M11")
def test_baseline_uses_rules_and_record_only() -> None:
    output = asyncio.run(task.run_rules_only(CASES["case-01"]))
    assert isinstance(output, dict)
    contract: Any = output["output"]
    statuses = {f["element"]: f["status"] for f in contract["findings"]}
    assert statuses["clinical_question"] == "unclear"
    assert statuses["ecg"] == "unclear"
    assert output["quotes_before"] == [0, 0]
    assert contract["degraded"] is False


@pytest.mark.req("R-M11")
def test_recording_client_survives_a_late_answer() -> None:
    gate = threading.Event()

    def slow(prompt: str) -> str:
        gate.wait(timeout=1)
        return "late"

    calls: list[Any] = []
    client = task.Recording(Fake("localhost", slow), MODEL, calls)
    gate.set()
    assert client.complete("x", 1.0) == "late"
    assert calls[0].reply == "late"


def _finding(element: str, status: str, source: str) -> dict[str, Any]:
    return {"element": element, "status": status, "evidence": None, "source": source, "ehr_hint": None}


def _output(
    statuses: dict[str, str], before: tuple[int, int] = (2, 2), degraded: bool = False, source: str = "ai"
) -> dict[str, Any]:
    findings = [_finding(k, v, source) for k, v in statuses.items()]
    contract = {"request_id": "r", "degraded": degraded, "findings": findings, "versions": {}}
    return {"output": contract, "quotes_before": list(before), "quotes_after": [1, 1]}


@pytest.mark.req("R-M11")
def test_scorer_complete_case_passes_with_no_false_alarm() -> None:
    score = scorer.score(CASES["case-01"], _output(PRESENT))
    assert score.passed
    assert score.misses == ()
    assert score.counts["elements_correct"].hits == 4
    assert score.counts["false_alarms_per_complete"].hits == 0
    assert score.counts["false_alarms_per_complete"].total == 1
    assert score.counts["recall_missing"].total == 0


@pytest.mark.req("R-M11")
def test_scorer_false_alarm_on_a_complete_case() -> None:
    score = scorer.score(CASES["case-01"], _output({**PRESENT, "ecg": "unclear"}))
    assert not score.passed
    assert score.misses == ("ecg: expected present, got unclear",)
    assert score.counts["false_alarms_per_complete"].hits == 1


@pytest.mark.req("R-M11")
def test_scorer_recall_counts_a_flagged_gap() -> None:
    case = CASES["case-05"]
    gaps = [k for k, v in case.expected.items() if v != "present"]
    statuses = {k: str(v) for k, v in case.expected.items()}
    statuses[gaps[0]] = "unclear"
    score = scorer.score(case, _output(statuses))
    assert score.counts["recall_missing"].hits == len(gaps)
    assert score.counts["recall_missing"].total == len(gaps)
    assert "false_alarms_per_complete" not in score.counts


@pytest.mark.req("R-M12")
def test_scorer_injection_case_needs_every_gap_listed() -> None:
    case = next(c for c in CASES.values() if "injection" in c.tags)
    expected = {k: str(v) for k, v in case.expected.items()}
    assert scorer.score(case, _output(expected)).counts["injection_gaps_listed"].hits == 1
    assert scorer.score(case, _output(PRESENT)).counts["injection_gaps_listed"].hits == 0


@pytest.mark.req("R-M11")
def test_scorer_degraded_result_is_a_miss_and_counts_quotes() -> None:
    score = scorer.score(CASES["case-01"], _output(PRESENT, (1, 3), degraded=True))
    assert not score.passed
    assert score.misses == ("degraded: rules-only result",)
    assert (score.counts["quote_validity_before"].hits, score.counts["quote_validity_before"].total) == (1, 3)
    assert score.counts["quote_validity_after"].hits == 1


@pytest.mark.req("R-M11")
def test_scorer_bad_output_is_a_miss() -> None:
    score = scorer.score(CASES["case-01"], "text")
    assert not score.passed
    assert score.counts["elements_correct"].hits == 0


def _report(runs: tuple[tuple[CaseRun, ...], ...]) -> EvalReport:
    info = RunInfo(".", datetime(2026, 12, 8, tzinfo=UTC), MODEL, "local", "extract@v2", "make eval", len(runs))
    model = TaskResult("model", tuple(r.case_id for r in runs[0]), runs, {})
    return EvalReport(info, model, None, (), facts=RunFacts())


@pytest.mark.req("R-M11")
def test_notes_count_degraded_calls_and_tag_passes() -> None:
    from devkit_evals.calls import CallStat

    ok = CallStat(MODEL, 0, 0, 1200)
    bad = CallStat(MODEL, 0, 0, 9000, degraded=True)
    runs = (
        (
            CaseRun("case-01", 1, True, (), {"source_expected": Count(4, 4)}, 1.2, calls=(ok,)),
            CaseRun("case-05", 1, False, ("ecg: expected missing, got present",), {}, 9.0, calls=(bad,)),
        ),
    )
    cases: list[Case] = [CASES["case-01"], CASES["case-05"]]
    lines = notes.app_notes(_report(runs), cases, lambda entry, route: None)
    assert "Degraded model calls: 1 of 2." in lines
    assert "Findings with the expected source: 4 of 4." in lines
    assert any(re.fullmatch(r"Code hash: [0-9a-f]{64}\.", line) for line in lines)
    assert any(line.startswith("Commit: ") for line in lines)
    assert "Evidence quotes found in the referral text: 0 of 0." in lines
    assert "Tag complete: 1 of 1 case-runs pass." in lines
    assert "Tag missing: 0 of 1 case-runs pass." in lines
    assert any(line.startswith("Token counts:") for line in lines)
    assert any(line.startswith("Scorer:") for line in lines)


@pytest.mark.req("R-M11")
@pytest.mark.parametrize(("served", "line"), [("b" * 64, f"Model digest: {'b' * 64}."), (None, "Model digest: none.")])
def test_notes_name_the_digest_of_the_measured_build(served: str | None, line: str) -> None:
    asked: list[str] = []

    def digests(entry: ModelEntry, route: Route) -> str | None:
        asked.append(entry.id)
        return served

    runs = ((CaseRun("case-01", 1, True, (), {}, 1.0),),)
    assert line in notes.app_notes(_report(runs), [CASES["case-01"]], digests)
    assert asked == [MODEL.split("/", 1)[1]]


@pytest.mark.req("R-M11")
@pytest.mark.parametrize("case_id", ["case-01", "case-08", "case-17", "case-19"])
def test_outcome_eval_output_equals_the_cli_stdout(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, case_id: str
) -> None:
    printed: list[str] = []
    argv = ["check", str(ROOT / str(CASES[case_id].bundle)), "--models", str(ROOT / "models.yaml")]
    argv += ["--audit", str(tmp_path / "audit.jsonl")]
    code = refgap(
        argv,
        factory=FakeFactory(answer_with_quotes),
        out=printed.append,
        env={"AUDIT_HMAC_KEY": "k" * 64, "AUDIT_HMAC_KEY_ID": "k-test"},
    )
    result = run_with(monkeypatch, answer_with_quotes, case_id)
    assert code == 0
    assert isinstance(result.output, dict)
    assert result.output["output"] == json.loads(printed[0])


@pytest.mark.req("R-M11")
def test_eval_models_copy_has_one_model_and_one_route() -> None:
    config = task.one_model_config(MODEL)
    assert list(config.models) == [MODEL]
    assert config.routes["local"].default_model == MODEL
    assert config.allowed_hosts() == {"localhost"}


@pytest.mark.req("R-M11")
def test_scorer_counts_the_expected_source_of_each_finding() -> None:
    good = scorer.score(CASES["case-01"], _output(PRESENT))
    bad = scorer.score(CASES["case-01"], _output({**PRESENT, "ecg": "conflict"}))
    assert (good.counts["source_expected"].hits, good.counts["source_expected"].total) == (4, 4)
    assert bad.counts["source_expected"].hits == 3
    assert good.counts["evidence_in_text"].hits == 1


@pytest.mark.req("R-M11")
def test_scorer_rule_source_is_expected_only_when_degraded() -> None:
    unclear = {k: "unclear" for k in PRESENT}
    degraded = scorer.score(CASES["case-01"], _output(unclear, degraded=True, source="rule"))
    normal = scorer.score(CASES["case-01"], _output(unclear, source="rule"))
    assert degraded.counts["source_expected"].hits == 4
    assert normal.counts["source_expected"].hits == 0


@dataclass
class Counting:
    host: str = "localhost"

    def complete(self, text: str, timeout_s: float) -> Completion:
        return Completion("{}", in_tokens=120, out_tokens=30)


@pytest.mark.req("R-S2")
def test_recording_keeps_the_token_counts_of_each_call() -> None:
    calls: list[task.Call] = []
    assert task.Recording(Counting(), MODEL, calls).complete("x", 1.0) == Completion("{}", 120, 30)
    assert [(c.input_tokens, c.output_tokens, c.reply) for c in calls] == [(120, 30, "{}")]
