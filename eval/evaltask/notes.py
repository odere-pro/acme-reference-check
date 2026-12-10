from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from devkit_evals.cases import Case
from devkit_evals.runner import EvalReport

from evaltask.stamp import stamp_lines

ROOT = Path(__file__).resolve().parents[2]
SCORER_LINES = (
    "Scorer: recall_missing counts a labelled gap as found when the output is not present.",
    "Scorer: false_alarms_per_complete counts each complete case-run with one element not present.",
)
USAGE_LINE = "Token counts: the gateway gives none, so calls.jsonl holds 0 tokens. Latency is measured."


def _tags(report: EvalReport, cases: Sequence[Case]) -> list[str]:
    tag_of = {c.id: next(t for t in c.tags if t != "unchecked") for c in cases}
    order = list(dict.fromkeys(tag_of[i] for i in report.model.case_ids if i in tag_of))
    lines = []
    for tag in order:
        rows = [r for run in report.model.runs for r in run if tag_of.get(r.case_id) == tag]
        lines.append(f"Tag {tag}: {sum(r.passed for r in rows)} of {len(rows)} case-runs pass.")
    return lines


EXTRA_COUNTS = (
    ("source_expected", "Findings with the expected source"),
    ("evidence_in_text", "Evidence quotes found in the referral text"),
)


def _extra(report: EvalReport) -> list[str]:
    rows = [r for run in report.model.runs for r in run]
    lines = []
    for key, label in EXTRA_COUNTS:
        counts = [r.counts[key] for r in rows if key in r.counts]
        lines.append(f"{label}: {sum(c.hits for c in counts)} of {sum(c.total for c in counts)}.")
    return lines


def app_notes(report: EvalReport, cases: Sequence[Case]) -> list[str]:
    calls = [c for run in report.model.runs for r in run for c in r.calls]
    degraded = sum(c.degraded for c in calls)
    head = f"Degraded model calls: {degraded} of {len(calls)}."
    return [head, *stamp_lines(ROOT), *_extra(report), *_tags(report, cases), *SCORER_LINES, USAGE_LINE]
