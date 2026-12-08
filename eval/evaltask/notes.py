from __future__ import annotations

from collections.abc import Sequence

from devkit_evals.cases import Case
from devkit_evals.runner import EvalReport

SCORER_LINE = (
    "Scorer: recall_missing counts an element labelled other than present as found when the output is not "
    "present. false_alarms_per_complete counts one per complete case-run with an element not present."
)
USAGE_LINE = "Token counts: the gateway gives no token counts, so calls.jsonl holds 0 tokens. Latency is measured."


def _tags(report: EvalReport, cases: Sequence[Case]) -> str:
    tag_of = {c.id: next(t for t in c.tags if t != "unchecked") for c in cases}
    order = list(dict.fromkeys(tag_of[i] for i in report.model.case_ids if i in tag_of))
    parts = []
    for tag in order:
        rows = [r for run in report.model.runs for r in run if tag_of.get(r.case_id) == tag]
        parts.append(f"{tag} {sum(r.passed for r in rows)} of {len(rows)}")
    return f"Pass by tag (case-runs): {'; '.join(parts)}."


def app_notes(report: EvalReport, cases: Sequence[Case]) -> list[str]:
    calls = [c for run in report.model.runs for r in run for c in r.calls]
    degraded = sum(c.degraded for c in calls)
    return [f"Degraded model calls: {degraded} of {len(calls)}.", _tags(report, cases), SCORER_LINE, USAGE_LINE]
