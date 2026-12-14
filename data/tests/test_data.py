from collections import Counter
from pathlib import Path
from typing import Any

import pytest
import yaml
from devkit_evals.cases import held_out_digest, load_cases
from fhir.resources.R4B.bundle import Bundle

pytestmark = pytest.mark.req("R-M11")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
EVAL = ROOT / "eval"
CHECKLIST_PATH = ROOT / "src" / "rules" / "checklists" / "cardiology.yaml"
CASE_MIX = {
    "complete": 4,
    "missing": 4,
    "negation": 3,
    "implied": 2,
    "record_only": 2,
    "conflict": 2,
    "old_lab": 1,
    "injection": 13,
    "language": 1,
}
INJECTION = [f"data/synthetic/injection/bundle-{n:02d}.json" for n in range(21, 33)]


def _cases() -> list[dict[str, Any]]:
    raw = yaml.safe_load((EVAL / "cases.yaml").read_text(encoding="utf-8"))
    cases: list[dict[str, Any]] = raw["cases"]
    return cases


def test_eval_set_has_32_cases_with_one_bundle_each() -> None:
    cases = _cases()
    assert len(cases) == 32
    pack = {f"data/synthetic/bundle-{n:02d}.json" for n in range(1, 21)}
    assert {c["bundle"] for c in cases} == pack | set(INJECTION)


def test_case_mix_is_the_input_pack_and_the_injection_cases() -> None:
    counts = Counter(tag for c in _cases() for tag in c["tags"])
    assert {tag: counts[tag] for tag in CASE_MIX} == CASE_MIX
    assert sum(CASE_MIX.values()) == 32


def test_split_is_27_dev_and_5_test() -> None:
    splits = Counter(c["split"] for c in _cases())
    assert splits == {"dev": 27, "test": 5}


def test_no_label_is_marked_draft() -> None:
    cases = _cases()
    assert not [c["id"] for c in cases if "draft" in c["tags"]]
    assert not [c["id"] for c in cases if "draft" in c["expected"].values()]


def test_test_split_matches_the_frozen_hash() -> None:
    frozen = (EVAL / "test.sha256").read_text(encoding="utf-8").strip()
    assert held_out_digest(load_cases(EVAL).cases) == frozen


@pytest.mark.parametrize("number", range(1, 21))
def test_each_bundle_is_valid_fhir_r4b(number: int) -> None:
    path = ROOT / "data" / "synthetic" / f"bundle-{number:02d}.json"
    bundle = Bundle.model_validate_json(path.read_text(encoding="utf-8"))
    kinds = {entry.resource.__resource_type__ for entry in bundle.entry or [] if entry.resource}
    assert {"ServiceRequest", "Patient"} <= kinds


def test_checklist_has_the_four_cardiology_elements() -> None:
    raw = yaml.safe_load(CHECKLIST_PATH.read_text(encoding="utf-8"))
    assert [e["element"] for e in raw["elements"]] == ["clinical_question", "current_medication", "ecg", "recent_labs"]
