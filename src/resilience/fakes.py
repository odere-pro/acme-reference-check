from __future__ import annotations


class FakeClock:
    def __init__(self) -> None:
        self._elapsed_s = 0.0
        self.sleeps: tuple[float, ...] = ()

    def monotonic(self) -> float:
        return self._elapsed_s

    def sleep(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("negative_sleep")
        self.sleeps = (*self.sleeps, seconds)
        self._elapsed_s += seconds
