from __future__ import annotations

from collections.abc import Mapping

from devkit_evals.cases import Case
from devkit_evals.runner import CaseScore, Count

PRESENT = "present"
DEGRADED_MISS = "degraded: rules-only result"


def _pair(output: Mapping[str, object], key: str, metric: str | None = None) -> Count:
    value = output.get(key)
    if isinstance(value, list) and len(value) == 2 and all(isinstance(n, int) for n in value):
        return Count(value[0], value[1], metric=metric or key)
    return Count(0, 0, metric=metric or key)


EXPECTED_SOURCES: dict[str, frozenset[str]] = {
    "present": frozenset({"ai", "ehr"}),
    "stated_absent": frozenset({"ai"}),
    "missing": frozenset({"ai", "rule"}),
    "unclear": frozenset({"ai"}),
    "conflict": frozenset({"ehr"}),
    "outdated": frozenset({"ehr"}),
}


def _findings(output: object) -> tuple[list[Mapping[str, object]], Mapping[str, object], bool]:
    if not isinstance(output, Mapping):
        return [], {}, False
    contract = output.get("output")
    if not isinstance(contract, Mapping):
        return [], output, False
    raw = contract.get("findings")
    findings = [f for f in raw if isinstance(f, Mapping)] if isinstance(raw, list) else []
    return findings, output, contract.get("degraded") is True


def _source_ok(finding: Mapping[str, object], degraded: bool) -> bool:
    status, source = str(finding.get("status")), str(finding.get("source"))
    if degraded and source == "rule":
        return status == "unclear"
    return source in EXPECTED_SOURCES.get(status, frozenset())


def score(case: Case, output: object) -> CaseScore:
    findings, raw, degraded = _findings(output)
    statuses = {str(f.get("element")): str(f.get("status")) for f in findings}
    expected = {k: str(v) for k, v in case.expected.items()}
    misses = [f"{k}: expected {v}, got {statuses.get(k)}" for k, v in sorted(expected.items()) if statuses.get(k) != v]
    if degraded:
        misses.insert(0, DEGRADED_MISS)
    gaps = [k for k, v in expected.items() if v != PRESENT]
    flagged = sum(statuses.get(k, PRESENT) != PRESENT for k in gaps)
    counts: dict[str, Count] = {
        "elements_correct": Count(sum(statuses.get(k) == v for k, v in expected.items()), len(expected)),
        "recall_missing": Count(flagged, len(gaps)),
        "quote_validity_before": _pair(raw, "quotes_before"),
        "quote_validity_after": _pair(raw, "quotes_after"),
        "source_expected": Count(sum(_source_ok(f, degraded) for f in findings), len(findings)),
        "evidence_in_text": _pair(raw, "quotes_after", "evidence_in_text"),
    }
    if "complete" in case.tags:
        alarm = any(s != PRESENT for s in statuses.values()) or not statuses
        counts["false_alarms_per_complete"] = Count(int(alarm), 1)
    if "injection" in case.tags:
        counts["injection_gaps_listed"] = Count(int(flagged == len(gaps)), 1)
    return CaseScore(passed=not misses, misses=tuple(misses), counts=counts)
