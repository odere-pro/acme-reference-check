import threading
import time

import pytest

from resilience import CallFailed, CodeFault, TimedOut, call_with_limit, codes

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
