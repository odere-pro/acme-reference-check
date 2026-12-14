from __future__ import annotations

import os
from collections.abc import Sequence
from pathlib import Path

from devkit_evals.cases import Case
from devkit_evals.runner import EvalReport

from config import DigestSource, load_models
from evaltask.stamp import stamp_lines
from gateway.clients import real_digests

ROOT = Path(__file__).resolve().parents[2]
SCORER_LINES = (
    "Scorer: recall_missing counts a labelled gap as found when the output is not present.",
    "Scorer: false_alarms_per_complete counts each complete case-run with one element not present.",
)
USAGE_LINE = "Token counts: the gateway gives the counts of the model, or 0. Latency is measured."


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


def _digest(model: str, digests: DigestSource) -> str:
    config = load_models(ROOT / "models.yaml")
    entry = config.models.get(model)
    served = digests(entry, config.routes[entry.route]) if entry else None
    return f"Model digest: {served or 'none'}."


def app_notes(report: EvalReport, cases: Sequence[Case], digests: DigestSource | None = None) -> list[str]:
    calls = [c for run in report.model.runs for r in run for c in r.calls]
    degraded = sum(c.degraded for c in calls)
    head = f"Degraded model calls: {degraded} of {len(calls)}."
    digest = _digest(report.info.model, digests or real_digests(os.environ))
    lines = [head, *stamp_lines(ROOT), digest, *_extra(report), *_tags(report, cases)]
    return [*lines, *SCORER_LINES, USAGE_LINE]
