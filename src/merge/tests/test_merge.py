from datetime import date

import pytest

from config.files import load_rules
from extract import Item
from merge import Finding, merge
from rules import CHECKLIST_PATH, RecordFact, Rules

pytestmark = pytest.mark.req("R-M7")

NAMES = ["clinical_question", "current_medication", "ecg", "recent_labs"]
QUESTION = Item(element="clinical_question", status="present", quote="Question: stable angina?")
NO_MEDS = Item(element="current_medication", status="stated_absent", quote="No regular medication.")
ECG = Item(element="ecg", status="present", quote="ECG done last week.")
LABS = Item(element="recent_labs", status="missing", quote=None)


def _rules() -> Rules:
    return load_rules(CHECKLIST_PATH)


def _facts(meds: int = 0, labs: bool | None = None) -> dict[str, RecordFact]:
    lab = RecordFact("recent_labs", 0 if labs is None else 1, None if labs is None else date(2026, 10, 1), labs)
    return {"current_medication": RecordFact("current_medication", meds), "recent_labs": lab}


def _by_name(findings: list[Finding]) -> dict[str, Finding]:
    return {f.element: f for f in findings}


def _ai(*items: Item) -> dict[str, Item]:
    return {item.element: item for item in items}


def test_outcome_text_against_record_is_conflict() -> None:
    found = _by_name(merge(_rules(), _facts(meds=2), _ai(QUESTION, NO_MEDS, ECG, LABS)))
    assert found["current_medication"] == Finding(
        element="current_medication", status="conflict", evidence=NO_MEDS.quote, source="ehr", ehr_hint=2
    )


def test_stated_absent_without_record_items_stays_stated_absent() -> None:
    found = _by_name(merge(_rules(), _facts(meds=0), _ai(QUESTION, NO_MEDS, ECG, LABS)))
    assert found["current_medication"].status == "stated_absent"
    assert found["current_medication"].source == "ai"


def test_text_present_without_record_item_is_not_a_conflict() -> None:
    meds = Item(element="current_medication", status="present", quote="Medication: Ramipril 5 mg.")
    found = _by_name(merge(_rules(), _facts(meds=0), _ai(meds)))
    assert found["current_medication"] == Finding(
        element="current_medication", status="present", evidence=meds.quote, source="ai"
    )


@pytest.mark.parametrize("status", ["missing", "unclear"])
def test_record_fills_a_medicine_that_the_text_does_not_show(status: str) -> None:
    meds = Item.model_validate({"element": "current_medication", "status": status, "quote": None})
    found = _by_name(merge(_rules(), _facts(meds=2), _ai(meds)))
    assert found["current_medication"].status == "present"
    assert found["current_medication"].source == "ehr"
    assert found["current_medication"].ehr_hint == 2


def test_old_lab_is_outdated_even_when_the_text_says_recent() -> None:
    labs = Item(element="recent_labs", status="present", quote="Labs recent.")
    found = _by_name(merge(_rules(), _facts(labs=True), _ai(labs)))
    assert found["recent_labs"].status == "outdated"
    assert found["recent_labs"].source == "ehr"
    assert found["recent_labs"].evidence == "lab 2026-10-01"


def test_recent_lab_in_the_record_is_present() -> None:
    found = _by_name(merge(_rules(), _facts(labs=False), _ai(LABS)))
    assert found["recent_labs"] == Finding(
        element="recent_labs", status="present", evidence="lab 2026-10-01", source="ehr", ehr_hint=1
    )


def test_no_lab_in_the_record_keeps_the_model_status() -> None:
    found = _by_name(merge(_rules(), _facts(), _ai(LABS)))
    assert found["recent_labs"] == Finding(element="recent_labs", status="missing", evidence=None, source="ai")


def test_skipped_element_is_unclear_with_source_rule() -> None:
    found = _by_name(merge(_rules(), _facts(), _ai(QUESTION)))
    assert found["ecg"] == Finding(element="ecg", status="unclear", evidence=None, source="rule")


def test_no_model_result_keeps_the_record_findings() -> None:
    found = _by_name(merge(_rules(), _facts(meds=1, labs=True), None))
    assert found["clinical_question"] == Finding(element="clinical_question", status="unclear", source="rule")
    assert found["current_medication"].source == "ehr"
    assert found["recent_labs"].status == "outdated"


def test_one_finding_per_element_in_checklist_order() -> None:
    findings = merge(_rules(), _facts(), _ai(LABS, ECG, NO_MEDS, QUESTION))
    assert [f.element for f in findings] == NAMES


def test_finding_refuses_an_unknown_field() -> None:
    with pytest.raises(ValueError, match="extra"):
        Finding.model_validate({"element": "ecg", "status": "present", "source": "ai", "note": "x"})


def test_outcome_text_present_with_record_medicines_keeps_its_quote() -> None:
    meds = Item(element="current_medication", status="present", quote="Medication: Ramipril 5 mg.")
    found = _by_name(merge(_rules(), _facts(meds=2), _ai(meds)))
    assert found["current_medication"] == Finding(
        element="current_medication", status="present", evidence=meds.quote, source="ai"
    )


def test_no_record_facts_keep_the_text_findings() -> None:
    found = _by_name(merge(_rules(), {}, _ai(QUESTION, NO_MEDS, ECG, LABS)))
    assert found["recent_labs"] == Finding(element="recent_labs", status="missing", source="ai")
    assert found["current_medication"] == Finding(
        element="current_medication", status="stated_absent", evidence=NO_MEDS.quote, source="ai"
    )
