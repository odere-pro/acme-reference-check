import json
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest

from api.fakes import MemoryFeedbackSink
from api.feedback import FeedbackLine, FeedbackWriteFailed, FileFeedbackSink
from api.ports import FeedbackSink

pytestmark = pytest.mark.req("R-S1")


def _line(request_id: str) -> FeedbackLine:
    return FeedbackLine.build(
        ts=datetime(2026, 12, 1, 9, 0, tzinfo=UTC),
        request_id=request_id,
        user="gp-test-user",
        element="ecg",
        action="accept",
    )


def _file_sink(tmp_path: Path) -> tuple[FeedbackSink, Callable[[], list[str]]]:
    path = tmp_path / "out" / "feedback.jsonl"
    return FileFeedbackSink(path), lambda: path.read_text(encoding="utf-8").splitlines()


def _memory_sink(tmp_path: Path) -> tuple[FeedbackSink, Callable[[], list[str]]]:
    sink = MemoryFeedbackSink()
    return sink, lambda: [line.to_json() for line in sink.lines]


def _blocked_file_sink(tmp_path: Path) -> FeedbackSink:
    blocked = tmp_path / "blocked"
    blocked.write_text("", encoding="utf-8")
    return FileFeedbackSink(blocked / "feedback.jsonl")


SINKS = {"file": _file_sink, "memory": _memory_sink}
BROKEN: dict[str, Callable[[Path], FeedbackSink]] = {
    "file": _blocked_file_sink,
    "memory": lambda tmp_path: MemoryFeedbackSink(broken=True),
}


@pytest.mark.parametrize("kind", sorted(SINKS))
def test_each_write_keeps_one_line_in_order(kind: str, tmp_path: Path) -> None:
    sink, lines = SINKS[kind](tmp_path)
    sink.write(_line("req-0001"))
    sink.write(_line("req-0002"))
    assert [json.loads(text)["request_id"] for text in lines()] == ["req-0001", "req-0002"]


@pytest.mark.parametrize("kind", sorted(BROKEN))
def test_a_failed_write_raises_feedback_write_failed(kind: str, tmp_path: Path) -> None:
    with pytest.raises(FeedbackWriteFailed):
        BROKEN[kind](tmp_path).write(_line("req-0001"))


def test_a_line_with_free_text_is_refused() -> None:
    with pytest.raises(ValueError, match="bad_request"):
        _line("free text with spaces")
