from __future__ import annotations

from typing import Protocol

from api.feedback import FeedbackLine


class FeedbackSink(Protocol):
    def write(self, line: FeedbackLine) -> None: ...
