import json
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest

from audit import AuditLine, AuditWriteFailed, patient_ref_hash, sha256_text
from audit.fakes import MemoryAuditSink
from audit.line import DailyAuditSink, FileAuditSink
from audit.ports import AuditSink

pytestmark = pytest.mark.req("R-M10")

KEY = b"contract-test-key"


def _line(request_id: str) -> AuditLine:
    return AuditLine.build(
        ts=datetime(2026, 12, 1, 9, 0, tzinfo=UTC),
        request_id=request_id,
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
        in_hash=sha256_text("text"),
        out_hash=sha256_text("out"),
        result="ok",
    )


def _file_sink(tmp_path: Path) -> tuple[AuditSink, Callable[[], list[str]]]:
    path = tmp_path / "out" / "audit.jsonl"
    return FileAuditSink(path), lambda: path.read_text(encoding="utf-8").splitlines()


def _memory_sink(tmp_path: Path) -> tuple[AuditSink, Callable[[], list[str]]]:
    sink = MemoryAuditSink()
    return sink, lambda: [line.to_json() for line in sink.lines]


def _blocked_file_sink(tmp_path: Path) -> AuditSink:
    blocked = tmp_path / "blocked"
    blocked.write_text("", encoding="utf-8")
    return FileAuditSink(blocked / "audit.jsonl")


def _daily_sink(tmp_path: Path) -> tuple[AuditSink, Callable[[], list[str]]]:
    path = tmp_path / "out" / "audit-2026-12-01.jsonl"
    return DailyAuditSink(tmp_path / "out"), lambda: path.read_text(encoding="utf-8").splitlines()


def _blocked_daily_sink(tmp_path: Path) -> AuditSink:
    blocked = tmp_path / "blocked"
    blocked.write_text("", encoding="utf-8")
    return DailyAuditSink(blocked)


SINKS = {"file": _file_sink, "memory": _memory_sink, "daily": _daily_sink}


def _broken_memory_sink(tmp_path: Path) -> AuditSink:
    return MemoryAuditSink(broken=True)


BROKEN: dict[str, Callable[[Path], AuditSink]] = {
    "file": _blocked_file_sink,
    "memory": _broken_memory_sink,
    "daily": _blocked_daily_sink,
}


@pytest.mark.parametrize("kind", sorted(SINKS))
def test_each_write_keeps_one_line_in_order(kind: str, tmp_path: Path) -> None:
    sink, lines = SINKS[kind](tmp_path)
    sink.write(_line("req-0001"))
    sink.write(_line("req-0002"))
    kept = [json.loads(text)["request_id"] for text in lines()]
    assert kept == ["req-0001", "req-0002"]


@pytest.mark.parametrize("kind", sorted(BROKEN))
def test_a_failed_write_raises_audit_write_failed(kind: str, tmp_path: Path) -> None:
    sink = BROKEN[kind](tmp_path)
    with pytest.raises(AuditWriteFailed):
        sink.write(_line("req-0001"))
