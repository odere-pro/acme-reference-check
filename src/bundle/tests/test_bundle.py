import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from bundle.adapter import BadBundle, load_bundle, read_bundle
from bundle.model import Referral
from config import ModelEntry, Route, Settings, load_models, resolve
from config.files import load_prompt, load_rules
from gateway import ModelClient
from pipeline import Deps, run_check
from privacy import has_personal_data, mask

pytestmark = pytest.mark.req("R-M1")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
SYNTHETIC = ROOT / "data" / "synthetic"


def _raw(number: int) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((SYNTHETIC / f"bundle-{number:02d}.json").read_text(encoding="utf-8"))
    return data


def _without(data: dict[str, Any], kind: str) -> str:
    entries = [e for e in data["entry"] if e["resource"]["resourceType"] != kind]
    return json.dumps({**data, "entry": entries})


@pytest.mark.parametrize("number", range(1, 21))
def test_each_synthetic_bundle_loads_into_one_referral(number: int) -> None:
    referral = load_bundle(SYNTHETIC / f"bundle-{number:02d}.json")
    assert isinstance(referral, Referral)
    assert referral.request_id == f"sr-{number:03d}"
    assert referral.patient_ref == f"Patient/pat-{number:03d}"
    assert referral.authored_on == date(2026, 11, 28)
    assert referral.text
    assert len(referral.medications) == 2
    assert len(referral.labs) == 1


def test_record_parts_keep_status_code_and_date() -> None:
    referral = load_bundle(SYNTHETIC / "bundle-18.json")
    assert [m.status for m in referral.medications] == ["active", "active"]
    assert referral.labs[0].code == "2345-7"
    assert referral.labs[0].effective == date(2024, 6, 14)


def test_identity_from_the_patient_masks_the_referral_text() -> None:
    for number in range(1, 21):
        referral = load_bundle(SYNTHETIC / f"bundle-{number:02d}.json")
        masked = mask(referral.text, referral.identity).text
        assert not has_personal_data(masked, referral.identity)
        assert "[NAME-1]" in masked


def test_missing_file_gives_bad_bundle(tmp_path: Path) -> None:
    with pytest.raises(BadBundle) as error:
        load_bundle(tmp_path / "absent.json")
    assert error.value.code == "bad_bundle"


@pytest.mark.parametrize("raw", ["", "not json", "[]", '{"resourceType": "Patient"}'])
def test_broken_json_gives_bad_bundle(raw: str) -> None:
    with pytest.raises(BadBundle) as error:
        read_bundle(raw)
    assert str(error.value) == "bad_bundle"


def test_empty_bundle_gives_bad_bundle() -> None:
    with pytest.raises(BadBundle):
        read_bundle(json.dumps({"resourceType": "Bundle", "type": "collection", "entry": []}))


@pytest.mark.parametrize("kind", ["ServiceRequest", "Patient"])
def test_bundle_without_a_needed_resource_gives_bad_bundle(kind: str) -> None:
    with pytest.raises(BadBundle):
        read_bundle(_without(_raw(1), kind))


def test_error_holds_no_bundle_text() -> None:
    data = _raw(1)
    data["entry"][0]["resource"]["authoredOn"] = "not a date"
    with pytest.raises(BadBundle) as error:
        read_bundle(json.dumps(data))
    assert str(error.value) == "bad_bundle"
    assert error.value.__cause__ is None


def test_empty_referral_text_gives_an_empty_text() -> None:
    data = _raw(1)
    data["entry"][0]["resource"].pop("note")
    referral = read_bundle(json.dumps(data))
    assert referral.text == ""


def _dated(authored: str, lab: str) -> dict[str, Any]:
    data = _raw(1)
    for entry in data["entry"]:
        resource = entry["resource"]
        if resource["resourceType"] == "ServiceRequest":
            resource["authoredOn"] = authored
        if resource["resourceType"] == "Observation":
            resource["effectiveDateTime"] = lab
    return data


def _write(tmp_path: Path, data: dict[str, Any]) -> Path:
    path = tmp_path / "bundle.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def _deps() -> Deps:
    config = load_models()
    return Deps(FakeFactory(), config, load_rules(), load_prompt(), resolve(config, Settings()))


@dataclass
class Fake:
    host: str

    def complete(self, text: str, timeout_s: float) -> str:
        return json.dumps({"items": []})


class FakeFactory:
    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Fake(route.host)


def test_outcome_a_referral_with_a_time_gives_a_result(tmp_path: Path) -> None:
    checked = run_check(_write(tmp_path, _dated("2026-12-01T10:00:00+01:00", "2026-10-14")), _deps())
    assert checked.failure is None
    assert checked.output.findings


@pytest.mark.parametrize(("authored", "lab"), [("2026-12", "2026-10-14"), ("2026-12-01", "2026")])
def test_outcome_a_partial_date_gives_bad_bundle(tmp_path: Path, authored: str, lab: str) -> None:
    with pytest.raises(BadBundle) as error:
        run_check(_write(tmp_path, _dated(authored, lab)), _deps())
    assert error.value.code == "bad_bundle"


@pytest.mark.parametrize(
    ("authored", "lab", "day", "lab_day"),
    [
        ("2026-12-01T00:30:00+01:00", "2026-10-14T23:30:00-02:00", date(2026, 11, 30), date(2026, 10, 15)),
        ("2026-12-01T10:00:00Z", "2026-10-14", date(2026, 12, 1), date(2026, 10, 14)),
    ],
)
def test_each_date_is_the_utc_date(authored: str, lab: str, day: date, lab_day: date) -> None:
    referral = read_bundle(json.dumps(_dated(authored, lab)))
    assert referral.authored_on == day
    assert referral.labs[0].effective == lab_day
