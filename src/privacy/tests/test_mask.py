import json
from pathlib import Path
from typing import Any

import pytest

from privacy import Identity, find_pii, has_personal_data, mask

pytestmark = pytest.mark.req("R-M4")

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "planted_identity.json"


def _fixture() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return data


def _identity() -> Identity:
    raw = _fixture()["identity"]
    return Identity(
        names=tuple(raw["names"]),
        pnrs=tuple(raw["pnrs"]),
        phones=tuple(raw["phones"]),
        addresses=tuple(raw["addresses"]),
    )


def test_planted_personal_data_is_masked() -> None:
    data = _fixture()
    masked = mask(data["text"], _identity())
    for value in data["planted"]:
        assert value not in masked.text
    for token in ("[NAME-1]", "[PNR-1]", "[PHONE-1]", "[ADDRESS-1]"):
        assert token in masked.text


def test_clinical_text_stays_the_same() -> None:
    masked = mask(_fixture()["text"], _identity())
    for kept in ("Question: stable angina?", "ECG done 2026-11-02, sinus rhythm.", "LDL 2093-3", "Ramipril 5 mg."):
        assert kept in masked.text


def test_the_same_value_gets_the_same_placeholder() -> None:
    masked = mask("Provberg called. Later Provberg called again.", _identity())
    assert masked.text == "[NAME-1] called. Later [NAME-1] called again."


def test_counts_hold_kinds_and_numbers_only() -> None:
    masked = mask(_fixture()["text"], _identity())
    assert set(masked.counts) == {"name", "pnr", "phone", "address"}
    assert all(isinstance(n, int) and n > 0 for n in masked.counts.values())


def test_patterns_mask_data_without_an_identity() -> None:
    data = _fixture()
    masked = mask(data["unknown_text"])
    for value in data["unknown_planted"]:
        assert value not in masked.text
    assert masked.counts == {"phone": 2, "pnr": 1, "address": 2}


def test_unmasked_text_has_personal_data() -> None:
    data = _fixture()
    assert has_personal_data(data["text"], _identity())
    assert has_personal_data(data["unknown_text"])
    assert has_personal_data("Seen by Provberg.", _identity())


def test_masked_text_has_no_personal_data() -> None:
    data = _fixture()
    assert not has_personal_data(mask(data["text"], _identity()).text, _identity())
    assert not has_personal_data(mask(data["unknown_text"]).text)


def test_empty_text_stays_empty() -> None:
    masked = mask("", _identity())
    assert masked.text == ""
    assert masked.counts == {}
    assert not has_personal_data("")


def test_find_pii_names_the_kinds_and_no_values() -> None:
    data = _fixture()
    kinds = find_pii(data["text"], _identity())
    assert set(kinds) == {"name", "pnr", "phone", "address"}
    assert not [value for value in data["planted"] if value in " ".join(kinds)]
    assert find_pii(mask(data["text"], _identity()).text, _identity()) == []
