from __future__ import annotations

import functools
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


OnChange = Callable[[State], None]
OnKeyChange = Callable[[str, State], None]


def _quiet(state: State) -> None:
    return None


def _quiet_key(key: str, state: State) -> None:
    return None


class Breaker:
    def __init__(self, policy: BreakerPolicy, clock: Clock, on_change: OnChange = _quiet) -> None:
        self._policy = policy
        self._clock = clock
        self._on_change = on_change
        self._lock = threading.Lock()
        self._faults = 0
        self._opened_at: float | None = None
        self._trial = False
        self._opens = 0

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

    def enter(self) -> int | None:
        with self._lock:
            state = self._state()
            if state is State.HALF_OPEN and not self._trial:
                self._trial = True
                return self._opens
            return self._opens if state is State.CLOSED else None

    def allow(self) -> bool:
        return self.enter() is not None

    def fault(self) -> None:
        with self._lock:
            state = self._state()
            self._trial = False
            if state is State.OPEN:
                return
            self._faults += 1
            opens = state is State.HALF_OPEN or self._faults >= self._policy.faults
            if opens:
                self._opened_at = self._clock.monotonic()
                self._faults = 0
                self._opens += 1
        if opens:
            self._on_change(State.OPEN)

    def success(self, opens: int | None = None) -> None:
        with self._lock:
            if opens is not None and opens != self._opens:
                return
            closes = self._opened_at is not None
            self._faults = 0
            self._opened_at = None
            self._trial = False
        if closes:
            self._on_change(State.CLOSED)

    def release(self) -> None:
        with self._lock:
            self._trial = False


class Breakers:
    def __init__(self, policy: BreakerPolicy, clock: Clock, on_change: OnKeyChange = _quiet_key) -> None:
        self._policy = policy
        self._clock = clock
        self._on_change = on_change
        self._lock = threading.Lock()
        self._breakers: dict[str, Breaker] = {}

    def get(self, key: str) -> Breaker:
        with self._lock:
            if key not in self._breakers:
                told = functools.partial(self._on_change, key)
                self._breakers = {**self._breakers, key: Breaker(self._policy, self._clock, told)}
            return self._breakers[key]

    def call[T](self, key: str, fn: Callable[[], T], counts: Callable[[Exception], bool]) -> T:
        breaker = self.get(key)
        opens = breaker.enter()
        if opens is None:
            raise CircuitOpen
        try:
            result = fn()
        except Exception as error:
            if counts(error):
                breaker.fault()
            else:
                breaker.release()
            raise
        breaker.success(opens)
        return result
