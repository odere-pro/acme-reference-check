from __future__ import annotations

import queue
import threading
from collections.abc import Callable

from resilience.errors import CallFailed, TimedOut

Errors = tuple[type[Exception], ...]


def call_with_limit[T](fn: Callable[[], T], wait_s: float, errors: Errors) -> T:
    box: queue.Queue[tuple[T] | None] = queue.Queue(maxsize=1)

    def work() -> None:
        try:
            box.put((fn(),))
        except errors:
            box.put(None)

    threading.Thread(target=work, daemon=True).start()
    try:
        answer = box.get(timeout=wait_s)
    except queue.Empty:
        raise TimedOut from None
    if answer is None:
        raise CallFailed
    return answer[0]
