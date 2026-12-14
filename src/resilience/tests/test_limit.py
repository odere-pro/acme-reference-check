import threading

import pytest

from resilience import CallFailed, TimedOut, call_with_limit, codes

pytestmark = pytest.mark.req("R-M10")

ERRORS = (OSError, ValueError)
SHORT_S = 0.05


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
