from collections.abc import Callable

import pytest

from resilience import RetryPolicy, Wait, retry
from resilience.fakes import FakeClock

pytestmark = pytest.mark.req("R-M9")

AT_ONCE = RetryPolicy(tries=3)
BACKOFF = RetryPolicy(tries=3, base_s=0.5, factor=2, cap_s=2)


class Flaky(Exception):
    pass


class Fatal(Exception):
    pass


def _calls(results: list[str | Exception], clock: FakeClock | None = None) -> tuple[list[float], Callable[[], str]]:
    seen: list[float] = []

    def call() -> str:
        seen.append(clock.monotonic() if clock else 0.0)
        result = results[min(len(seen) - 1, len(results) - 1)]
        if isinstance(result, Exception):
            raise result
        return result

    return seen, call


def _classify(wait: Wait) -> Callable[[Exception], Wait]:
    return lambda error: wait if isinstance(error, Flaky) else Wait.STOP


def test_outcome_a_good_first_call_runs_once() -> None:
    seen, call = _calls(["ok"])
    assert retry(call, AT_ONCE, FakeClock(), _classify(Wait.AT_ONCE)) == "ok"
    assert len(seen) == 1


def test_outcome_a_retryable_error_runs_again_until_a_good_answer() -> None:
    seen, call = _calls([Flaky(), Flaky(), "ok"])
    assert retry(call, AT_ONCE, FakeClock(), _classify(Wait.AT_ONCE)) == "ok"
    assert len(seen) == 3


def test_outcome_the_last_error_comes_back_after_the_last_try() -> None:
    last = Flaky()
    seen, call = _calls([Flaky(), Flaky(), last])
    with pytest.raises(Flaky) as error:
        retry(call, AT_ONCE, FakeClock(), _classify(Wait.AT_ONCE))
    assert error.value is last
    assert len(seen) == 3


def test_outcome_a_stop_error_comes_back_at_once() -> None:
    seen, call = _calls([Fatal(), "ok"])
    with pytest.raises(Fatal):
        retry(call, BACKOFF, FakeClock(), _classify(Wait.BACKOFF))
    assert len(seen) == 1


def test_one_try_gives_one_call() -> None:
    seen, call = _calls([Flaky(), "ok"])
    with pytest.raises(Flaky):
        retry(call, RetryPolicy(tries=1), FakeClock(), _classify(Wait.AT_ONCE))
    assert len(seen) == 1


def test_at_once_does_not_sleep() -> None:
    clock = FakeClock()
    _seen, call = _calls([Flaky(), Flaky(), "ok"])
    retry(call, BACKOFF, clock, _classify(Wait.AT_ONCE))
    assert (clock.sleeps, clock.monotonic()) == ((), 0.0)


def test_backoff_sleeps_the_backoff_values_and_tells_each_retry() -> None:
    clock = FakeClock()
    told: list[tuple[int, float]] = []
    seen, call = _calls([Flaky(), Flaky(), "ok"], clock)
    result = retry(call, BACKOFF, clock, _classify(Wait.BACKOFF), on_retry=lambda n, e, s: told.append((n, s)))
    assert (result, seen, clock.sleeps, told) == ("ok", [0.0, 0.5, 1.5], (0.5, 1.0), [(1, 0.5), (2, 1.0)])


def test_each_sleep_and_its_next_try_fit_before_the_deadline() -> None:
    clock = FakeClock()
    seen, call = _calls([Flaky(), Flaky(), "ok"], clock)
    assert retry(call, BACKOFF, clock, _classify(Wait.BACKOFF), deadline=1.6) == "ok"
    assert (seen, clock.sleeps) == ([0.0, 0.5, 1.5], (0.5, 1.0))


def test_a_wait_cut_to_the_deadline_stops_with_the_last_error() -> None:
    clock = FakeClock()
    last = Flaky()
    seen, call = _calls([Flaky(), last, "ok"], clock)
    with pytest.raises(Flaky) as error:
        retry(call, BACKOFF, clock, _classify(Wait.BACKOFF), deadline=1.5)
    assert (error.value is last, seen, clock.sleeps) == (True, [0.0, 0.5], (0.5,))


def test_no_retry_after_the_deadline() -> None:
    clock = FakeClock()
    clock.sleep(2.0)
    seen, call = _calls([Flaky(), "ok"], clock)
    with pytest.raises(Flaky):
        retry(call, BACKOFF, clock, _classify(Wait.BACKOFF), deadline=1.0)
    assert (len(seen), clock.sleeps) == (1, (2.0,))


MIN_TRY = RetryPolicy(tries=3, base_s=0.5, factor=2, cap_s=2, min_try_s=1.0)


def test_a_backoff_retry_runs_when_the_minimum_try_time_is_left_after_its_wait() -> None:
    clock = FakeClock()
    seen, call = _calls([Flaky(), "ok"], clock)
    assert retry(call, MIN_TRY, clock, _classify(Wait.BACKOFF), deadline=1.5) == "ok"
    assert (len(seen), clock.sleeps) == (2, (0.5,))


def test_a_backoff_retry_stops_when_less_than_the_minimum_try_time_is_left() -> None:
    clock = FakeClock()
    seen, call = _calls([Flaky(), "ok"], clock)
    with pytest.raises(Flaky):
        retry(call, MIN_TRY, clock, _classify(Wait.BACKOFF), deadline=1.4)
    assert (len(seen), clock.sleeps) == (1, ())


@pytest.mark.parametrize(("deadline", "calls"), [(1.0, 2), (0.9, 1)])
def test_an_at_once_retry_needs_the_minimum_try_time(deadline: float, calls: int) -> None:
    clock = FakeClock()
    seen, call = _calls([Flaky(), Flaky(), Flaky()], clock)
    with pytest.raises(Flaky):
        retry(call, RetryPolicy(tries=2, min_try_s=1.0), clock, _classify(Wait.AT_ONCE), deadline=deadline)
    assert (len(seen), clock.sleeps) == (calls, ())
