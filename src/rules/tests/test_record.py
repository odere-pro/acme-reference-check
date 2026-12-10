from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

import pytest

from bundle.adapter import load_bundle
from bundle.model import Lab, Medication, Referral
from config.files import load_rules
from rules import CHECKLIST_PATH, RecordFact, Rules, record_check, record_facts

pytestmark = pytest.mark.req("R-M3")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
SYNTHETIC = ROOT / "data" / "synthetic"
ASKED = date(2026, 11, 28)


def _rules() -> Rules:
    return load_rules(CHECKLIST_PATH)


def _bundle(number: int) -> Referral:
    return load_bundle(SYNTHETIC / f"bundle-{number:02d}.json")


def _labs(*labs: Lab) -> Referral:
    return replace(_bundle(1), labs=labs)


def _lab_fact(referral: Referral) -> RecordFact:
    fact = record_check(_rules().element("recent_labs"), referral)
    assert fact is not None
    return fact


def test_outcome_old_lab_is_outdated() -> None:
    fact = _lab_fact(_bundle(18))
    assert fact.outdated is True
    assert fact.count == 1
    assert fact.newest == date(2024, 6, 14)


def test_lab_at_the_limit_is_recent() -> None:
    fact = _lab_fact(_labs(Lab("2345-7", ASKED - timedelta(days=90))))
    assert fact.outdated is False


def test_lab_one_day_over_the_limit_is_outdated() -> None:
    fact = _lab_fact(_labs(Lab("2345-7", ASKED - timedelta(days=91))))
    assert fact.outdated is True


def test_newest_matching_lab_decides() -> None:
    old, new = Lab("2093-3", ASKED - timedelta(days=400)), Lab("2160-0", ASKED - timedelta(days=10))
    fact = _lab_fact(_labs(old, new))
    assert fact.newest == new.effective
    assert fact.outdated is False
    assert fact.count == 2


def test_outcome_a_lab_dated_after_the_referral_is_outdated() -> None:
    fact = _lab_fact(replace(_labs(Lab("2345-7", date(2027, 3, 1))), authored_on=date(2026, 12, 1)))
    assert fact.outdated is True
    assert fact.count == 1


def test_a_lab_after_the_referral_does_not_hide_a_recent_lab() -> None:
    recent, later = Lab("2093-3", ASKED - timedelta(days=10)), Lab("2160-0", ASKED + timedelta(days=1))
    fact = _lab_fact(_labs(recent, later))
    assert fact.newest == recent.effective
    assert fact.outdated is False
    assert fact.count == 2


def test_a_lab_on_the_referral_date_is_recent() -> None:
    fact = _lab_fact(_labs(Lab("2345-7", ASKED)))
    assert fact.outdated is False


def test_lab_with_a_code_off_the_checklist_does_not_count() -> None:
    fact = _lab_fact(_labs(Lab("9999-9", ASKED)))
    assert fact.count == 0
    assert fact.outdated is None


def test_active_medicines_are_counted() -> None:
    fact = record_check(_rules().element("current_medication"), _bundle(14))
    assert fact == RecordFact(element="current_medication", count=2)


@pytest.mark.parametrize("status", ["not-taken", "unknown", "stopped", "completed"])
def test_medicine_that_is_not_active_does_not_count(status: str) -> None:
    referral = replace(_bundle(1), medications=(Medication("Ramipril 5 mg", status),))
    fact = record_check(_rules().element("current_medication"), referral)
    assert fact is not None
    assert fact.count == 0


def test_text_only_element_has_no_record_fact() -> None:
    assert record_check(_rules().element("ecg"), _bundle(1)) is None


def test_record_facts_cover_each_record_element() -> None:
    facts = record_facts(_rules(), _bundle(18))
    assert list(facts) == ["current_medication", "recent_labs"]
    assert facts["recent_labs"].outdated is True
    assert facts["current_medication"].count == 2


def test_record_facts_keep_the_lab_fact_when_no_lab_matches() -> None:
    facts = record_facts(_rules(), _labs(Lab("9999-9", ASKED)))
    assert facts["recent_labs"] == RecordFact(element="recent_labs", count=0)


def test_record_facts_keep_the_lab_fact_when_each_lab_is_after_the_referral() -> None:
    later = date(2027, 3, 1)
    facts = record_facts(_rules(), replace(_labs(Lab("2345-7", later)), authored_on=date(2026, 12, 1)))
    assert facts["recent_labs"] == RecordFact(element="recent_labs", count=1, newest=later, outdated=True)
