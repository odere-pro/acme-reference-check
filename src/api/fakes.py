from __future__ import annotations

from api.feedback import FeedbackLine, FeedbackWriteFailed


class MemoryFeedbackSink:
    def __init__(self, broken: bool = False) -> None:
        self.broken = broken
        self.lines: list[FeedbackLine] = []

    def write(self, line: FeedbackLine) -> None:
        if self.broken:
            raise FeedbackWriteFailed
        self.lines.append(line)
