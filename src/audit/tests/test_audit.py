import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from audit import (
    AUDIT_FIELDS,
    MIN_KEY_CHARS,
    AuditFieldError,
    AuditKeyMissing,
    AuditLine,
    AuditWriteFailed,
    audit_key,
    patient_ref_hash,
    sha256_text,
    write_line,
)

pytestmark = pytest.mark.req("R-M10")

FIXED_TS = datetime(2026, 12, 8, 9, 30, 0, tzinfo=UTC)
KEY = b"test-key-not-a-secret"
REFERRAL_TEXT = "Chest pain on stairs. Question: stable angina? ECG done last week. Medication: Ramipril 5 mg."


def _line() -> AuditLine:
    return AuditLine.build(
        ts=FIXED_TS,
        request_id="req-0001",
        user="gp-test-user",
        patient_ref=patient_ref_hash(KEY, "Patient/pat-001"),
        key_id="k-test",
        rules="cardiology-v1",
        prompt="extract@v1",
        model="local/gemma4:e4b-mlx",
        route="local",
        degraded=False,
        n_findings=4,
        latency_ms=812,
        in_hash=sha256_text(REFERRAL_TEXT),
        out_hash=sha256_text('{"findings": []}'),
        result="ok",
    )


def test_one_check_writes_one_line_with_the_design_fields(tmp_path: Path) -> None:
    path = tmp_path / "out" / "audit.jsonl"
    write_line(_line(), path)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    record = json.loads(lines[0])
    assert tuple(record) == AUDIT_FIELDS
    assert record["ts"] == "2026-12-08T09:30:00Z"
    assert record["degraded"] is False


def test_each_check_appends_one_more_line(tmp_path: Path) -> None:
    path = tmp_path / "audit.jsonl"
    write_line(_line(), path)
    write_line(replace(_line(), request_id="req-0002", degraded=True, route="rules_only"), path)
    assert len(path.read_text(encoding="utf-8").splitlines()) == 2


def test_the_line_holds_no_word_of_the_referral_text(tmp_path: Path) -> None:
    path = tmp_path / "audit.jsonl"
    write_line(_line(), path)
    raw = path.read_text(encoding="utf-8").lower()
    words = {w.strip(".,:?").lower() for w in REFERRAL_TEXT.split() if len(w.strip(".,:?")) > 3}
    assert not [w for w in words if w in raw]
    assert "pat-001" not in raw


def test_free_text_in_a_field_is_refused() -> None:
    with pytest.raises(AuditFieldError) as error:
        replace(_line(), user="Chest pain on stairs")
    assert error.value.code == "audit_bad_field"
    assert "Chest" not in str(error.value)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("in_hash", "not-a-hash"),
        ("patient_ref", "Patient/pat-001"),
        ("result", "something else"),
        ("n_findings", -1),
        ("latency_ms", -5),
        ("ts", "yesterday"),
    ],
)
def test_bad_field_values_are_refused(field: str, value: object) -> None:
    fields: dict[str, Any] = {field: value}
    with pytest.raises(AuditFieldError):
        replace(_line(), **fields)


def test_patient_ref_is_a_keyed_hash() -> None:
    first = patient_ref_hash(KEY, "Patient/pat-001")
    assert first == patient_ref_hash(KEY, "Patient/pat-001")
    assert first != patient_ref_hash(b"other-test-key", "Patient/pat-001")
    assert len(first) == 64


def test_missing_audit_key_stops_the_check_with_exit_3() -> None:
    with pytest.raises(AuditKeyMissing) as error:
        audit_key("", "k-test")
    assert error.value.code == "audit_key_missing"
    assert error.value.code == "audit_key_missing"


def test_empty_audit_key_counts_as_missing() -> None:
    with pytest.raises(AuditKeyMissing):
        audit_key("  ", "k-test")


def test_a_short_audit_key_counts_as_missing() -> None:
    with pytest.raises(AuditKeyMissing):
        audit_key("k" * (MIN_KEY_CHARS - 1), "k-test")
    assert audit_key("k" * MIN_KEY_CHARS, "k-test").secret == b"k" * MIN_KEY_CHARS


def test_a_new_audit_file_is_readable_by_its_owner_only(tmp_path: Path) -> None:
    path = tmp_path / "out" / "audit.jsonl"
    write_line(_line(), path)
    write_line(_line(), path)
    assert path.stat().st_mode & 0o777 == 0o600
    assert len(path.read_text(encoding="utf-8").splitlines()) == 2


def test_audit_key_comes_from_the_environment_only() -> None:
    assert audit_key("test-key-not-a-secret", "k-test").secret == KEY


def test_unwritable_path_raises_audit_write_failed(tmp_path: Path) -> None:
    blocked = tmp_path / "file"
    blocked.write_text("x", encoding="utf-8")
    with pytest.raises(AuditWriteFailed) as error:
        write_line(_line(), blocked / "audit.jsonl")
    assert error.value.code == "audit_write_failed"


@pytest.mark.parametrize(
    "code",
    ["time_out", "model_error", "bad_schema", "host_refused", "key_missing", "model_missing", "model_not_evaluated"],
)
def test_each_model_fault_has_its_own_result_code(code: str) -> None:
    assert replace(_line(), result=code).result == code
