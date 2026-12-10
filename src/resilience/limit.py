from __future__ import annotations

import queue
import threading
from collections.abc import Callable

from resilience.config import LimitPolicy
from resilience.errors import Busy, CallFailed, CodeFault, TimedOut

Errors = tuple[type[Exception], ...]
THREAD_NAME = "model-call"


class Slots:
    def __init__(self, policy: LimitPolicy) -> None:
        self._free = threading.BoundedSemaphore(policy.threads)

    def take(self) -> bool:
        return self._free.acquire(blocking=False)

    def give(self) -> None:
        self._free.release()


def call_with_limit[T](fn: Callable[[], T], wait_s: float, errors: Errors, slots: Slots | None = None) -> T:
    if slots is not None and not slots.take():
        raise Busy
    box: queue.Queue[tuple[T] | type[Exception]] = queue.Queue(maxsize=1)

    def work() -> None:
        try:
            box.put((fn(),))
        except errors:
            box.put(CallFailed)
        except Exception as error:
            box.put(type(error))
        finally:
            if slots is not None:
                slots.give()

    threading.Thread(target=work, name=THREAD_NAME, daemon=True).start()
    try:
        answer = box.get(timeout=wait_s)
    except queue.Empty:
        raise TimedOut from None
    if answer is CallFailed:
        raise CallFailed
    if isinstance(answer, type):
        raise CodeFault(answer.__name__)
    return answer[0]
