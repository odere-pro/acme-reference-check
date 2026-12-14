from __future__ import annotations

from collections.abc import Callable, Sequence

from resilience.config import RetryPolicy
from resilience.ports import Clock

Classify = Callable[[Exception], float | None]


def retry[T](fn: Callable[[], T], policy: RetryPolicy, clock: Clock, classify: Classify) -> T:
    left = policy.retries
    while True:
        try:
            return fn()
        except Exception as error:
            delay = classify(error)
            if delay is None or left == 0:
                raise
        left -= 1
        if delay > 0:
            clock.sleep(delay)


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
