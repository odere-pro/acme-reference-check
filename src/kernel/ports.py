from __future__ import annotations

from datetime import datetime
from typing import Protocol


class Timer(Protocol):
    def monotonic(self) -> float: ...

    def sleep(self, seconds: float) -> None: ...


class Clock(Timer, Protocol):
    def now(self) -> datetime: ...
