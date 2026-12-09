from dataclasses import replace
from pathlib import Path

import pytest

from audit import DailyAuditSink, FileAuditSink, audit_sink
from audit.tests.test_audit import _line

pytestmark = pytest.mark.req("R-M10")


def test_each_utc_day_gets_its_own_audit_file(tmp_path: Path) -> None:
    sink = DailyAuditSink(tmp_path / "out")
    first = _line()
    sink.write(first)
    sink.write(replace(first, request_id="req-0002"))
    sink.write(replace(first, request_id="req-0003", ts="2026-12-09T00:00:01Z"))
    files = sorted(path.name for path in (tmp_path / "out").iterdir())
    assert files == ["audit-2026-12-08.jsonl", "audit-2026-12-09.jsonl"]
    assert len((tmp_path / "out" / "audit-2026-12-08.jsonl").read_text(encoding="utf-8").splitlines()) == 2


def test_a_daily_file_is_readable_by_its_owner_only(tmp_path: Path) -> None:
    DailyAuditSink(tmp_path).write(_line())
    assert (tmp_path / "audit-2026-12-08.jsonl").stat().st_mode & 0o777 == 0o600


def test_no_path_gives_the_daily_sink_and_a_path_gives_one_file(tmp_path: Path) -> None:
    assert audit_sink(None) == DailyAuditSink(Path("out"))
    assert audit_sink(tmp_path / "audit.jsonl") == FileAuditSink(tmp_path / "audit.jsonl")
