from datetime import UTC, datetime

import pytest

from audit import AuditKey
from config import Settings
from kernel import Code
from pipeline.trail import failure_line

pytestmark = pytest.mark.req("R-M10")

NOW = datetime(2026, 12, 14, 9, 0, tzinfo=UTC)


def test_two_keys_give_two_hashes_and_two_key_ids() -> None:
    old = failure_line(Code.INTERNAL_ERROR, AuditKey(b"old-test-key-0001", "k-old"), "u", 0, NOW)
    new = failure_line(Code.INTERNAL_ERROR, AuditKey(b"new-test-key-0002", "k-new"), "u", 0, NOW)
    assert old.patient_ref != new.patient_ref
    assert (old.key_id, new.key_id) == ("k-old", "k-new")


def test_settings_read_the_key_id() -> None:
    assert Settings.from_env({"AUDIT_HMAC_KEY_ID": "k-2026-12"}).audit_key_id == "k-2026-12"
    assert Settings.from_env({}).audit_key_id == ""
