from datetime import UTC, datetime, timedelta

import pytest

from kernel import SYSTEM_CLOCK, Clock
from kernel.fakes import FixedClock

pytestmark = pytest.mark.req("R-M9")


@pytest.fixture(params=["system", "fixed"])
def clock(request: pytest.FixtureRequest) -> Clock:
    return SYSTEM_CLOCK if request.param == "system" else FixedClock()


def test_now_gives_a_utc_time_with_its_offset(clock: Clock) -> None:
    moment = clock.now()
    assert moment.utcoffset() == timedelta(0)
    assert moment.tzinfo is not None


def test_monotonic_never_goes_back(clock: Clock) -> None:
    first = clock.monotonic()
    second = clock.monotonic()
    assert second >= first


def test_the_fixed_clock_moves_only_when_a_test_advances_it() -> None:
    clock = FixedClock(datetime(2026, 12, 1, 23, 30, tzinfo=UTC))
    clock.advance(1800.0)
    assert clock.monotonic() == 1800.0
    assert clock.now() == datetime(2026, 12, 2, 0, 0, tzinfo=UTC)


def test_the_fixed_clock_refuses_a_naive_start_and_a_step_back() -> None:
    with pytest.raises(ValueError, match="naive_start"):
        FixedClock(datetime(2026, 12, 1, 9, 0))
    with pytest.raises(ValueError, match="negative_step"):
        FixedClock().advance(-1.0)


def test_a_sleep_of_zero_keeps_the_time_and_a_negative_sleep_is_refused(clock: Clock) -> None:
    first = clock.monotonic()
    clock.sleep(0.0)
    assert clock.monotonic() >= first
    with pytest.raises(ValueError, match="negative_sleep"):
        clock.sleep(-1.0)


def test_the_fixed_clock_records_each_wait() -> None:
    clock = FixedClock()
    clock.sleep(1.5)
    clock.advance(1.0)
    clock.sleep(0.5)
    assert (clock.monotonic(), clock.sleeps) == (3.0, (1.5, 0.5))
