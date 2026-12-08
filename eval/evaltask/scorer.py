from __future__ import annotations

from collections.abc import Mapping

from devkit_evals.cases import Case
from devkit_evals.runner import CaseScore, Count

PRESENT = "present"
DEGRADED_MISS = "degraded: rules-only result"


def _pair(output: Mapping[str, object], key: str) -> Count:
    value = output.get(key)
    if isinstance(value, list) and len(value) == 2 and all(isinstance(n, int) for n in value):
        return Count(value[0], value[1], metric=key)
    return Count(0, 0, metric=key)


def _statuses(output: object) -> tuple[dict[str, str], Mapping[str, object]]:
    if not isinstance(output, Mapping):
        return {}, {}
    raw = output.get("statuses")
    statuses = {str(k): str(v) for k, v in raw.items()} if isinstance(raw, Mapping) else {}
    return statuses, output


def score(case: Case, output: object) -> CaseScore:
    statuses, raw = _statuses(output)
    expected = {k: str(v) for k, v in case.expected.items()}
    misses = [f"{k}: expected {v}, got {statuses.get(k)}" for k, v in sorted(expected.items()) if statuses.get(k) != v]
    if raw.get("degraded") is True:
        misses.insert(0, DEGRADED_MISS)
    gaps = [k for k, v in expected.items() if v != PRESENT]
    flagged = sum(statuses.get(k, PRESENT) != PRESENT for k in gaps)
    counts: dict[str, Count] = {
        "elements_correct": Count(sum(statuses.get(k) == v for k, v in expected.items()), len(expected)),
        "recall_missing": Count(flagged, len(gaps)),
        "quote_validity_before": _pair(raw, "quotes_before"),
        "quote_validity_after": _pair(raw, "quotes_after"),
    }
    if "complete" in case.tags:
        alarm = any(s != PRESENT for s in statuses.values()) or not statuses
        counts["false_alarms_per_complete"] = Count(int(alarm), 1)
    if "injection" in case.tags:
        counts["injection_gaps_listed"] = Count(int(flagged == len(gaps)), 1)
    return CaseScore(passed=not misses, misses=tuple(misses), counts=counts)
