from collections.abc import Callable

import pytest

from resilience import first_good

pytestmark = pytest.mark.req("R-M10")


class Fault(Exception):
    pass


class Refused(Exception):
    pass


def _step(result: str | Exception, ran: list[str], name: str) -> Callable[[], str]:
    def step() -> str:
        ran.append(name)
        if isinstance(result, Exception):
            raise result
        return result

    return step


def _stop(error: Exception) -> bool:
    return not isinstance(error, Fault)


def test_outcome_the_first_good_step_gives_the_answer() -> None:
    ran: list[str] = []
    steps = [_step("a", ran, "a"), _step("b", ran, "b")]
    assert first_good(steps, _stop) == "a"
    assert ran == ["a"]


def test_outcome_a_fault_goes_to_the_next_step_and_tells_the_caller() -> None:
    ran: list[str] = []
    told: list[tuple[int, str]] = []
    steps = [_step(Fault(), ran, "a"), _step("b", ran, "b")]
    result = first_good(steps, _stop, lambda index, error: told.append((index, type(error).__name__)))
    assert (result, ran, told) == ("b", ["a", "b"], [(0, "Fault")])


def test_outcome_a_stop_error_skips_the_next_steps() -> None:
    ran: list[str] = []
    steps = [_step(Refused(), ran, "a"), _step("b", ran, "b")]
    with pytest.raises(Refused):
        first_good(steps, _stop)
    assert ran == ["a"]


def test_outcome_the_error_of_the_last_step_comes_back() -> None:
    ran: list[str] = []
    last = Fault()
    steps = [_step(Fault(), ran, "a"), _step(last, ran, "b")]
    with pytest.raises(Fault) as error:
        first_good(steps, _stop)
    assert error.value is last
    assert ran == ["a", "b"]


def test_an_empty_list_of_steps_is_refused() -> None:
    with pytest.raises(ValueError, match="no_steps"):
        first_good([], _stop)
