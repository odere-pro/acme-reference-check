import json
from dataclasses import asdict
from pathlib import Path

import pytest

from audit import AUDIT_FIELDS, AuditFieldError, AuditKeyMissing, AuditLine, audit_key, write_line
from audit.tests.test_audit import _line

pytestmark = pytest.mark.req("R-M10")

SECRET = "test-key-not-a-secret"


def test_the_audit_key_holds_its_key_id() -> None:
    key = audit_key(SECRET, " k-2026-12 ")
    assert (key.secret, key.key_id) == (SECRET.encode(), "k-2026-12")
    assert SECRET not in repr(key)


@pytest.mark.parametrize("key_id", ["", "  ", "two words", "k;rm"])
def test_no_key_id_or_a_bad_key_id_stops_the_start(key_id: str) -> None:
    with pytest.raises(AuditKeyMissing) as error:
        audit_key(SECRET, key_id)
    assert error.value.code == "audit_key_missing"


def test_each_line_holds_the_key_id(tmp_path: Path) -> None:
    path = tmp_path / "audit.jsonl"
    write_line(_line(), path)
    record = json.loads(path.read_text(encoding="utf-8"))
    assert "key_id" in AUDIT_FIELDS
    assert record["key_id"] == "k-test"


def test_a_key_id_that_is_not_a_token_is_refused() -> None:
    with pytest.raises(AuditFieldError) as error:
        AuditLine(**{**asdict(_line()), "key_id": "k id"})
    assert error.value.field == "key_id"
