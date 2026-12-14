from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from bundle.model import Referral
from config.schema import ChecklistElement
from rules.checklist import Rules

ACTIVE = "active"


@dataclass(frozen=True)
class RecordFact:
    element: str
    count: int
    newest: date | None = None
    outdated: bool | None = None


def _medication(element: ChecklistElement, referral: Referral) -> RecordFact:
    return RecordFact(element.element, sum(m.status == ACTIVE for m in referral.medications))


def _lab(element: ChecklistElement, referral: Referral) -> RecordFact:
    dates = [lab.effective for lab in referral.labs if lab.code in element.codes]
    if not dates or element.max_lab_age_days is None:
        return RecordFact(element.element, len(dates))
    before = [day for day in dates if day <= referral.authored_on]
    if not before:
        return RecordFact(element.element, len(dates), max(dates), True)
    newest = max(before)
    age = (referral.authored_on - newest).days
    return RecordFact(element.element, len(dates), newest, age > element.max_lab_age_days)


def record_check(element: ChecklistElement, referral: Referral) -> RecordFact | None:
    if element.record == "medication":
        return _medication(element, referral)
    if element.record == "lab":
        return _lab(element, referral)
    return None


def record_facts(rules: Rules, referral: Referral) -> dict[str, RecordFact]:
    facts = (record_check(rules.element(name), referral) for name in rules.names())
    return {fact.element: fact for fact in facts if fact is not None}
