import dataclasses

import pytest

from resilience import BadRetryPolicy, ResilienceError, RetryPolicy, codes

pytestmark = pytest.mark.req("R-M10")


def test_empty_mapping_gives_the_default_of_2_retries() -> None:
    assert RetryPolicy.from_mapping({}) == RetryPolicy(retries=2)


def test_a_mapping_sets_the_retries() -> None:
    assert RetryPolicy.from_mapping({"retries": 0}) == RetryPolicy(retries=0)


def test_policy_is_frozen() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        RetryPolicy().retries = 5  # type: ignore[misc]


@pytest.mark.parametrize("value", [-1, 1.5, "2", True, None])
def test_a_bad_retry_count_is_refused(value: object) -> None:
    with pytest.raises(BadRetryPolicy) as error:
        RetryPolicy.from_mapping({"retries": value})
    assert error.value.code == codes.BAD_CONFIG
    assert isinstance(error.value, ResilienceError)


def test_direct_construction_is_validated() -> None:
    with pytest.raises(BadRetryPolicy):
        RetryPolicy(retries=-2)
