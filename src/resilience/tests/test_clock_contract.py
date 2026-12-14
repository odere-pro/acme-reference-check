import pytest

from resilience import Clock
from resilience.fakes import FakeClock

pytestmark = pytest.mark.req("R-M10")


def test_monotonic_starts_at_zero_and_never_goes_back() -> None:
    clock: Clock = FakeClock()
    first = clock.monotonic()
    clock.sleep(0.0)
    assert clock.monotonic() >= first == 0.0


def test_sleep_moves_the_fake_clock_and_records_each_wait() -> None:
    clock = FakeClock()
    clock.sleep(1.5)
    clock.sleep(0.5)
    assert (clock.monotonic(), clock.sleeps) == (2.0, (1.5, 0.5))


def test_a_negative_sleep_is_refused() -> None:
    with pytest.raises(ValueError, match="negative_sleep"):
        FakeClock().sleep(-1.0)
