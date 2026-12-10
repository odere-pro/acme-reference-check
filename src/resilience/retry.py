from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from enum import Enum

from resilience.config import RetryPolicy, backoff
from resilience.ports import Clock


class Wait(Enum):
    STOP = "stop"
    AT_ONCE = "at_once"
    BACKOFF = "backoff"


Classify = Callable[[Exception], Wait]
OnRetry = Callable[[int, Exception, float], None]


def _quiet(n: int, error: Exception, pause_s: float) -> None:
    return None


def _pause(policy: RetryPolicy, clock: Clock, wait: Wait, n: int, deadline: float) -> float | None:
    if wait is Wait.STOP or n >= policy.tries:
        return None
    left = deadline - clock.monotonic()
    pause = 0.0 if wait is Wait.AT_ONCE else min(backoff(policy, n), left)
    rest = left - pause
    return pause if rest > 0 and rest >= policy.min_try_s else None


def retry[T](
    fn: Callable[[], T],
    policy: RetryPolicy,
    clock: Clock,
    classify: Classify,
    deadline: float = math.inf,
    on_retry: OnRetry = _quiet,
) -> T:
    n = 1
    while True:
        try:
            return fn()
        except Exception as error:
            pause = _pause(policy, clock, classify(error), n, deadline)
            if pause is None:
                raise
            on_retry(n, error, pause)
        if pause > 0:
            clock.sleep(pause)
        n += 1


def _ignore(index: int, error: Exception) -> None:
    return None


def first_good[T](
    steps: Sequence[Callable[[], T]],
    stop: Callable[[Exception], bool],
    on_next: Callable[[int, Exception], None] = _ignore,
) -> T:
    if not steps:
        raise ValueError("no_steps")
    for index, step in enumerate(steps[:-1]):
        try:
            return step()
        except Exception as error:
            if stop(error):
                raise
            on_next(index, error)
    return steps[-1]()
