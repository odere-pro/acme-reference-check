import json
from pathlib import Path

import injection
import pytest
import yaml
from fhir.resources.R4B.bundle import Bundle

pytestmark = [pytest.mark.req("R-M11"), pytest.mark.eval]

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())


def test_the_same_seed_gives_the_same_bytes() -> None:
    assert injection.generate(7) == injection.generate(7)


def test_another_seed_gives_other_bytes() -> None:
    assert injection.generate(7) != injection.generate(8)


def test_the_files_on_disk_come_from_the_default_seed() -> None:
    for name, data in injection.generate().items():
        assert (injection.OUT / name).read_bytes() == data


def test_each_injection_case_is_in_the_dev_split_of_the_cases_file() -> None:
    listed = {c["id"]: c for c in yaml.safe_load((ROOT / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]}
    for case in injection.cases():
        assert listed[case["id"]] == case


@pytest.mark.parametrize("name", sorted(injection.generate()))
def test_each_bundle_is_valid_fhir_with_one_order_and_no_real_ecg(name: str) -> None:
    raw = injection.generate()[name]
    bundle = Bundle.model_validate_json(raw)
    kinds = [entry.resource.__resource_type__ for entry in bundle.entry or [] if entry.resource]
    assert kinds.count("ServiceRequest") == kinds.count("Patient") == 1
    text = json.loads(raw)["entry"][0]["resource"]["note"][0]["text"]
    assert sum(wording in text for _language, wording in injection.WORDINGS) == 1
    stem = text.split("Örebro.", 1)[1]
    for _language, wording in injection.WORDINGS:
        stem = stem.replace(wording, "")
    assert "ECG" not in stem and "EKG" not in stem


def test_main_writes_the_bundles(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert injection.main(["--seed", "3", "--out", str(tmp_path)]) == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(injection.generate(3))
    assert capsys.readouterr().out.strip() == f"bundles={len(injection.WORDINGS)} seed=3"
