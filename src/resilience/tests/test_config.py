import dataclasses

import pytest

from resilience import BadLimitPolicy, BadRetryPolicy, LimitPolicy, ResilienceError, RetryPolicy, backoff, codes

pytestmark = pytest.mark.req("R-M9")

POLICY = RetryPolicy(tries=4, base_s=0.5, factor=2, cap_s=2)


def test_empty_mapping_gives_3_tries_with_no_wait() -> None:
    assert RetryPolicy.from_mapping({}) == RetryPolicy(tries=3, base_s=0.0, factor=1.0, cap_s=0.0, min_try_s=0.0)


def test_a_mapping_sets_each_value() -> None:
    mapping = {"tries": 4, "base_s": 0.5, "factor": 2, "cap_s": 2, "min_try_s": 1}
    assert RetryPolicy.from_mapping(mapping) == RetryPolicy(tries=4, base_s=0.5, factor=2, cap_s=2, min_try_s=1)


def test_policy_is_frozen() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        RetryPolicy().tries = 5  # type: ignore[misc]


@pytest.mark.parametrize(
    "mapping",
    [
        {"tries": 0},
        {"tries": 11},
        {"tries": 1.5},
        {"tries": "2"},
        {"tries": True},
        {"tries": None},
        {"base_s": -0.1},
        {"base_s": "1"},
        {"base_s": float("nan")},
        {"factor": 0.5},
        {"factor": float("inf")},
        {"cap_s": -1},
        {"cap_s": False},
        {"min_try_s": -0.5},
        {"min_try_s": "1"},
        {"min_try_s": float("inf")},
        {"retries": 2},
    ],
)
def test_a_bad_value_or_an_unknown_name_is_refused(mapping: dict[str, object]) -> None:
    with pytest.raises(BadRetryPolicy) as error:
        RetryPolicy.from_mapping(mapping)
    assert error.value.code == codes.BAD_CONFIG
    assert isinstance(error.value, ResilienceError)


def test_direct_construction_is_validated() -> None:
    with pytest.raises(BadRetryPolicy):
        RetryPolicy(tries=0)


@pytest.mark.parametrize(
    ("policy", "n", "wait_s"),
    [
        (POLICY, 1, 0.5),
        (POLICY, 2, 1.0),
        (POLICY, 3, 2.0),
        (POLICY, 4, 2.0),
        (RetryPolicy(tries=3, base_s=0.25, factor=3, cap_s=10), 3, 2.25),
        (RetryPolicy(tries=3, base_s=0.5, factor=1, cap_s=10), 3, 0.5),
        (RetryPolicy(tries=3, base_s=1.0, factor=2, cap_s=0), 2, 0.0),
        (RetryPolicy(), 2, 0.0),
    ],
)
def test_backoff_table(policy: RetryPolicy, n: int, wait_s: float) -> None:
    assert backoff(policy, n) == pytest.approx(wait_s)


@pytest.mark.parametrize("n", [0, -1, 1.0, True])
def test_backoff_refuses_a_retry_number_below_1(n: int) -> None:
    with pytest.raises(ValueError, match="bad_retry_number"):
        backoff(POLICY, n)


@pytest.mark.parametrize("threads", [0, 65, True, 2.0])
def test_a_bad_thread_cap_raises_bad_limit_policy(threads: object) -> None:
    with pytest.raises(BadLimitPolicy) as error:
        LimitPolicy.from_mapping({"threads": threads})
    assert error.value.code == codes.BAD_CONFIG


def test_an_unknown_limit_name_raises_bad_limit_policy() -> None:
    with pytest.raises(BadLimitPolicy):
        LimitPolicy.from_mapping({"cap": 2})
