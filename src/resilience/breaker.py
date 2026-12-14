from __future__ import annotations

import threading
from collections.abc import Callable
from enum import Enum

from resilience.config import BreakerPolicy
from resilience.errors import CircuitOpen
from resilience.ports import Clock


class State(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class Breaker:
    def __init__(self, policy: BreakerPolicy, clock: Clock) -> None:
        self._policy = policy
        self._clock = clock
        self._lock = threading.Lock()
        self._faults = 0
        self._opened_at: float | None = None
        self._trial = False

    def _state(self) -> State:
        if self._opened_at is None:
            return State.CLOSED
        if self._clock.monotonic() - self._opened_at < self._policy.cool_s:
            return State.OPEN
        return State.HALF_OPEN

    @property
    def state(self) -> State:
        with self._lock:
            return self._state()

    def allow(self) -> bool:
        with self._lock:
            state = self._state()
            if state is State.HALF_OPEN and not self._trial:
                self._trial = True
                return True
            return state is State.CLOSED

    def fault(self) -> None:
        with self._lock:
            state = self._state()
            self._trial = False
            if state is State.OPEN:
                return
            self._faults += 1
            if state is State.HALF_OPEN or self._faults >= self._policy.faults:
                self._opened_at = self._clock.monotonic()
                self._faults = 0

    def success(self) -> None:
        with self._lock:
            self._faults = 0
            self._opened_at = None
            self._trial = False

    def release(self) -> None:
        with self._lock:
            self._trial = False


class Breakers:
    def __init__(self, policy: BreakerPolicy, clock: Clock) -> None:
        self._policy = policy
        self._clock = clock
        self._lock = threading.Lock()
        self._breakers: dict[str, Breaker] = {}

    def get(self, key: str) -> Breaker:
        with self._lock:
            if key not in self._breakers:
                self._breakers = {**self._breakers, key: Breaker(self._policy, self._clock)}
            return self._breakers[key]

    def call[T](self, key: str, fn: Callable[[], T], counts: Callable[[Exception], bool]) -> T:
        breaker = self.get(key)
        if not breaker.allow():
            raise CircuitOpen
        try:
            result = fn()
        except Exception as error:
            if counts(error):
                breaker.fault()
            else:
                breaker.release()
            raise
        breaker.success()
        return result
