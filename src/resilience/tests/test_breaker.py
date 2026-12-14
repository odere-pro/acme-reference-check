import dataclasses

import pytest

from resilience import BadBreakerPolicy, Breaker, BreakerPolicy, Breakers, CircuitOpen, State, codes
from resilience.fakes import FakeClock

pytestmark = pytest.mark.req("R-M9")

POLICY = BreakerPolicy(faults=3, cool_s=30.0)


def _breaker(faults: int, wait_s: float) -> tuple[Breaker, FakeClock]:
    clock = FakeClock()
    breaker = Breaker(POLICY, clock)
    for _ in range(faults):
        breaker.fault()
    clock.sleep(wait_s)
    return breaker, clock


@pytest.mark.parametrize(
    ("faults", "wait_s", "state"),
    [
        (0, 0.0, State.CLOSED),
        (1, 0.0, State.CLOSED),
        (2, 100.0, State.CLOSED),
        (3, 0.0, State.OPEN),
        (3, 29.9, State.OPEN),
        (3, 30.0, State.HALF_OPEN),
        (3, 100.0, State.HALF_OPEN),
        (4, 0.0, State.OPEN),
    ],
)
def test_each_fault_count_and_cool_down_gives_the_state(faults: int, wait_s: float, state: State) -> None:
    breaker, _clock = _breaker(faults, wait_s)
    assert breaker.state is state
    assert breaker.allow() is (state is not State.OPEN)


def test_half_open_allows_one_trial_call_only() -> None:
    breaker, _clock = _breaker(3, 30.0)
    assert (breaker.allow(), breaker.allow()) == (True, False)


def test_a_failed_trial_opens_the_breaker_for_a_new_cool_down() -> None:
    breaker, clock = _breaker(3, 30.0)
    breaker.allow()
    breaker.fault()
    clock.sleep(29.9)
    before = breaker.state
    clock.sleep(0.1)
    assert (before, breaker.state) == (State.OPEN, State.HALF_OPEN)


def test_a_late_fault_in_the_open_state_keeps_the_cool_down() -> None:
    breaker, clock = _breaker(3, 20.0)
    breaker.fault()
    clock.sleep(10.0)
    assert breaker.state is State.HALF_OPEN


def test_an_error_that_does_not_count_keeps_the_fault_count() -> None:
    breaker, _clock = _breaker(2, 0.0)
    breaker.release()
    breaker.fault()
    assert breaker.state is State.OPEN


def test_a_good_trial_closes_the_breaker_and_clears_the_count() -> None:
    breaker, _clock = _breaker(3, 30.0)
    breaker.allow()
    breaker.success()
    breaker.fault()
    breaker.fault()
    assert breaker.state is State.CLOSED


def test_a_released_trial_lets_the_next_call_try() -> None:
    breaker, _clock = _breaker(3, 30.0)
    breaker.allow()
    breaker.release()
    assert (breaker.state, breaker.allow()) == (State.HALF_OPEN, True)


def _down() -> None:
    raise ConnectionError("down")


def _refused() -> None:
    raise PermissionError("refused")


def _counts(error: Exception) -> bool:
    return isinstance(error, ConnectionError)


def test_breakers_keep_one_state_for_each_key() -> None:
    breakers = Breakers(POLICY, FakeClock())
    for _ in range(3):
        with pytest.raises(ConnectionError):
            breakers.call("a", _down, _counts)
    with pytest.raises(CircuitOpen) as error:
        breakers.call("a", _down, _counts)
    assert (error.value.code, breakers.call("b", lambda: 7, _counts)) == (codes.CIRCUIT_OPEN, 7)


def test_an_error_that_does_not_count_leaves_the_breaker_closed() -> None:
    breakers = Breakers(POLICY, FakeClock())
    for _ in range(5):
        with pytest.raises(PermissionError):
            breakers.call("a", _refused, _counts)
    assert breakers.get("a").state is State.CLOSED


def test_empty_mapping_gives_the_default_policy() -> None:
    assert BreakerPolicy.from_mapping({}) == BreakerPolicy(faults=3, cool_s=30.0)


def test_policy_is_frozen() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        POLICY.faults = 5  # type: ignore[misc]


@pytest.mark.parametrize(
    "mapping",
    [
        {"faults": 0},
        {"faults": 101},
        {"faults": True},
        {"faults": 2.0},
        {"cool_s": 0},
        {"cool_s": -1},
        {"cool_s": float("inf")},
        {"cool_s": "30"},
        {"half_open": 1},
    ],
)
def test_a_bad_mapping_raises_bad_breaker_policy(mapping: dict[str, object]) -> None:
    with pytest.raises(BadBreakerPolicy) as error:
        BreakerPolicy.from_mapping(mapping)
    assert error.value.code == codes.BAD_CONFIG


def _late_success(breakers: Breakers) -> str:
    for _ in range(POLICY.faults):
        with pytest.raises(ConnectionError):
            breakers.call("m", _down, lambda error: True)
    return "late"


def test_a_late_success_of_a_call_that_started_before_the_open_keeps_the_breaker_open() -> None:
    changes: list[tuple[str, State]] = []
    breakers = Breakers(POLICY, FakeClock(), lambda key, state: changes.append((key, state)))
    assert breakers.call("m", lambda: _late_success(breakers), lambda error: True) == "late"
    assert (breakers.get("m").state, changes) == (State.OPEN, [("m", State.OPEN)])


def test_a_good_trial_after_the_cool_down_tells_the_open_and_the_close() -> None:
    changes: list[tuple[str, State]] = []
    clock = FakeClock()
    breakers = Breakers(POLICY, clock, lambda key, state: changes.append((key, state)))
    _late_success(breakers)
    clock.sleep(POLICY.cool_s)
    breakers.call("m", lambda: "good", lambda error: True)
    breakers.call("m", lambda: "good", lambda error: True)
    assert changes == [("m", State.OPEN), ("m", State.CLOSED)]
