import threading
import time

import pytest

from resilience import Busy, CallFailed, CodeFault, LimitPolicy, Slots, TimedOut, call_with_limit, codes
from resilience.limit import THREAD_NAME

pytestmark = pytest.mark.req("R-M10")

ERRORS = (OSError, ValueError)
SHORT_S = 0.05
LONG_S = 30.0


def test_outcome_a_fast_call_gives_its_answer() -> None:
    assert call_with_limit(lambda: "answer", 1.0, ERRORS) == "answer"


def test_outcome_a_slow_call_gives_time_out() -> None:
    gate = threading.Event()

    def hang() -> str:
        gate.wait()
        return "late"

    with pytest.raises(TimedOut) as error:
        call_with_limit(hang, SHORT_S, ERRORS)
    gate.set()
    assert error.value.code == codes.TIME_OUT


def test_outcome_a_listed_error_gives_call_failed() -> None:
    def down() -> str:
        raise ConnectionError("down")

    with pytest.raises(CallFailed) as error:
        call_with_limit(down, 1.0, ERRORS)
    assert error.value.code == codes.CALL_FAILED


@pytest.mark.req("R-M9")
def test_outcome_an_unlisted_error_ends_the_wait_at_once_with_code_fault(capfd: pytest.CaptureFixture[str]) -> None:
    def broken() -> str:
        raise TypeError("bad code")

    started = time.monotonic()
    with pytest.raises(CodeFault) as error:
        call_with_limit(broken, LONG_S, ERRORS)
    assert time.monotonic() - started < LONG_S / 2
    assert (error.value.code, error.value.kind) == (codes.CALL_FAILED, "TypeError")
    assert capfd.readouterr().err == ""


def _model_threads(before: frozenset[threading.Thread] = frozenset()) -> list[threading.Thread]:
    return [thread for thread in threading.enumerate() if thread.name == THREAD_NAME and thread not in before]


@pytest.mark.req("R-M9")
def test_outcome_over_the_cap_a_call_gives_busy_at_once_and_a_slot_frees_when_the_thread_ends() -> None:
    gate = threading.Event()
    slots = Slots(LimitPolicy(threads=2))
    before = frozenset(_model_threads())

    def hang() -> str:
        gate.wait()
        return "late"

    for _ in range(2):
        with pytest.raises(TimedOut):
            call_with_limit(hang, SHORT_S, ERRORS, slots)
    with pytest.raises(Busy) as error:
        call_with_limit(hang, SHORT_S, ERRORS, slots)
    assert (error.value.code, len(_model_threads(before))) == (codes.BUSY, 2)
    gate.set()
    for thread in _model_threads(before):
        thread.join()
    assert call_with_limit(lambda: "answer", 1.0, ERRORS, slots) == "answer"
