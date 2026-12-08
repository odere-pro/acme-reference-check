from __future__ import annotations

from datetime import UTC, datetime, timedelta

START = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)


class FixedClock:
    def __init__(self, start: datetime = START) -> None:
        if start.utcoffset() is None:
            raise ValueError("naive_start")
        self._start = start.astimezone(UTC)
        self._elapsed_s = 0.0
        self.sleeps: tuple[float, ...] = ()

    def monotonic(self) -> float:
        return self._elapsed_s

    def now(self) -> datetime:
        return self._start + timedelta(seconds=self._elapsed_s)

    def sleep(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("negative_sleep")
        self.sleeps = (*self.sleeps, seconds)
        self.advance(seconds)

    def advance(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("negative_step")
        self._elapsed_s += seconds
