"""The record wins for facts. Code decides `conflict` and `outdated`; no model decides them."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

from extract import Item
from rules import RecordFact, Rules

Status = Literal["present", "stated_absent", "missing", "unclear", "conflict", "outdated"]
Source = Literal["rule", "ehr", "ai"]


class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    element: str
    status: Status
    evidence: str | None = None
    source: Source
    ehr_hint: int | None = None


def _from_text(name: str, ai: dict[str, Item] | None) -> Finding:
    item = ai.get(name) if ai is not None else None
    if item is None:
        return Finding(element=name, status="unclear", source="rule")
    return Finding(element=name, status=item.status, evidence=item.quote, source="ai")


def _medication(text: Finding, fact: RecordFact) -> Finding:
    if fact.count == 0 or text.status == "present":
        return text
    if text.status == "stated_absent":
        return text.model_copy(update={"status": "conflict", "source": "ehr", "ehr_hint": fact.count})
    return Finding(element=text.element, status="present", source="ehr", ehr_hint=fact.count)


def _lab(text: Finding, fact: RecordFact) -> Finding:
    if fact.newest is None:
        return text
    status: Status = "outdated" if fact.outdated else "present"
    evidence = f"lab {fact.newest.isoformat()}"
    return Finding(element=text.element, status=status, evidence=evidence, source="ehr", ehr_hint=fact.count)


def merge(rules: Rules, facts: dict[str, RecordFact], ai: dict[str, Item] | None) -> list[Finding]:
    """One finding per checklist element, in checklist order."""
    findings = []
    for name in rules.names():
        text = _from_text(name, ai)
        fact = facts.get(name)
        kind = rules.element(name).record
        if fact is not None and kind == "medication":
            text = _medication(text, fact)
        elif fact is not None and kind == "lab":
            text = _lab(text, fact)
        findings.append(text)
    return findings
