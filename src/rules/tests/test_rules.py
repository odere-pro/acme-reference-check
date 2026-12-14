from pathlib import Path

import pytest
import yaml

from config import ConfigError
from config.files import load_rules
from rules import CHECKLIST_PATH, Rules

pytestmark = pytest.mark.req("R-M2")

LOINC = ["2093-3", "13457-7", "2160-0", "718-7", "2345-7", "2823-3", "4548-4", "33762-6"]


def _rules() -> Rules:
    return load_rules(CHECKLIST_PATH)


def _copy(tmp_path: Path, change: str) -> Path:
    raw = yaml.safe_load(CHECKLIST_PATH.read_text(encoding="utf-8"))
    if change == "unknown_field":
        raw["elements"][0]["priority"] = "high"
    if change == "unknown_top_field":
        raw["owner"] = "someone"
    if change == "lab_without_codes":
        raw["elements"][3].pop("codes")
    if change == "lab_with_empty_codes":
        raw["elements"][3]["codes"] = []
    path = tmp_path / "checklist.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return path


def test_checklist_has_the_four_elements_of_decision_s2_in_order() -> None:
    assert _rules().names() == ["clinical_question", "current_medication", "ecg", "recent_labs"]


@pytest.mark.req("R-M2")
def test_checklist_loads_from_any_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    rules = load_rules()
    assert rules.version == "cardiology-v2"
    assert rules.names() == ["clinical_question", "current_medication", "ecg", "recent_labs"]


def test_lab_element_has_90_days_and_8_loinc_codes() -> None:
    labs = _rules().element("recent_labs")
    assert labs.max_lab_age_days == 90
    assert labs.codes == LOINC


def test_absent_ok_values_follow_decision_s16() -> None:
    rules = _rules()
    assert {name: rules.element(name).absent_ok for name in rules.names()} == {
        "clinical_question": False,
        "current_medication": True,
        "ecg": True,
        "recent_labs": False,
    }


def test_record_kind_of_each_element() -> None:
    rules = _rules()
    assert rules.text_only() == ["clinical_question", "ecg"]
    assert rules.element("current_medication").record == "medication"
    assert rules.element("recent_labs").record == "lab"


def test_version_names_the_checklist() -> None:
    assert _rules().version == "cardiology-v2"


@pytest.mark.parametrize("change", ["unknown_field", "unknown_top_field"])
def test_checklist_with_an_unknown_field_fails(tmp_path: Path, change: str) -> None:
    with pytest.raises(ConfigError) as error:
        load_rules(_copy(tmp_path, change))
    assert error.value.code == "bad_checklist"


def test_missing_checklist_gives_bad_checklist(tmp_path: Path) -> None:
    with pytest.raises(ConfigError) as error:
        load_rules(tmp_path / "absent.yaml")
    assert error.value.code == "bad_checklist"


def test_unknown_element_name_is_refused() -> None:
    with pytest.raises(KeyError) as error:
        _rules().element("blood_type")
    assert error.value.args == ("blood_type",)


@pytest.mark.parametrize("change", ["lab_without_codes", "lab_with_empty_codes"])
def test_lab_element_without_codes_gives_bad_checklist(tmp_path: Path, change: str) -> None:
    with pytest.raises(ConfigError) as error:
        load_rules(_copy(tmp_path, change))
    assert error.value.code == "bad_checklist"


@pytest.mark.req("R-M12")
def test_terms_name_the_ecg_only() -> None:
    assert _rules().terms() == {"ecg": ("ECG", "EKG", "electrocardiogram", "elektrokardiogram")}
