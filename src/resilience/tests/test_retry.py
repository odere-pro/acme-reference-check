from collections.abc import Callable

import pytest

from resilience import RetryPolicy, retry
from resilience.fakes import FakeClock

pytestmark = pytest.mark.req("R-M10")


class Flaky(Exception):
    pass


class Fatal(Exception):
    pass


def _calls(results: list[str | Exception]) -> tuple[list[int], Callable[[], str]]:
    seen: list[int] = []

    def call() -> str:
        seen.append(len(seen))
        result = results[min(len(seen) - 1, len(results) - 1)]
        if isinstance(result, Exception):
            raise result
        return result

    return seen, call


def _classify(delay: float) -> Callable[[Exception], float | None]:
    return lambda error: delay if isinstance(error, Flaky) else None


def test_outcome_a_good_first_call_runs_once() -> None:
    seen, call = _calls(["ok"])
    assert retry(call, RetryPolicy(retries=2), FakeClock(), _classify(0.0)) == "ok"
    assert len(seen) == 1


def test_outcome_a_retryable_error_runs_again_until_a_good_answer() -> None:
    seen, call = _calls([Flaky(), Flaky(), "ok"])
    assert retry(call, RetryPolicy(retries=2), FakeClock(), _classify(0.0)) == "ok"
    assert len(seen) == 3


def test_outcome_the_last_error_comes_back_after_the_retries() -> None:
    last = Flaky()
    seen, call = _calls([Flaky(), Flaky(), last])
    with pytest.raises(Flaky) as error:
        retry(call, RetryPolicy(retries=2), FakeClock(), _classify(0.0))
    assert error.value is last
    assert len(seen) == 3


def test_outcome_a_stop_error_comes_back_at_once() -> None:
    seen, call = _calls([Fatal(), "ok"])
    with pytest.raises(Fatal):
        retry(call, RetryPolicy(retries=2), FakeClock(), _classify(0.0))
    assert len(seen) == 1


def test_zero_retries_gives_one_call() -> None:
    seen, call = _calls([Flaky(), "ok"])
    with pytest.raises(Flaky):
        retry(call, RetryPolicy(retries=0), FakeClock(), _classify(0.0))
    assert len(seen) == 1


def test_a_zero_delay_does_not_sleep_and_a_positive_delay_sleeps() -> None:
    clock = FakeClock()
    _seen, call = _calls([Flaky(), "ok"])
    retry(call, RetryPolicy(retries=1), clock, _classify(0.0))
    waited = FakeClock()
    _seen, call = _calls([Flaky(), Flaky(), "ok"])
    retry(call, RetryPolicy(retries=2), waited, _classify(0.25))
    assert (clock.sleeps, clock.monotonic()) == ((), 0.0)
    assert (waited.sleeps, waited.monotonic()) == ((0.25, 0.25), 0.5)
