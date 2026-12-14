import dataclasses
from collections.abc import Callable

import pytest

from secure import BadSecureConfig, BodyPolicy, LocalRoutePolicy, SecureError, codes, has_local_route

pytestmark = pytest.mark.req("R-M10")


def test_empty_mapping_gives_the_default_body_policy() -> None:
    policy = BodyPolicy.from_mapping({})
    assert policy.max_bytes == 1_048_576
    assert policy.media_types == frozenset({"application/fhir+json", "application/json"})


def test_a_mapping_sets_the_body_policy() -> None:
    policy = BodyPolicy.from_mapping({"max_bytes": 10, "media_types": ["Text/Plain"]})
    assert policy == BodyPolicy(max_bytes=10, media_types=frozenset({"text/plain"}))


def test_empty_mapping_gives_the_default_local_route() -> None:
    policy = LocalRoutePolicy.from_mapping({})
    assert policy.kind == "ollama"
    assert policy.hosts == frozenset({"localhost", "127.0.0.1", "::1"})


def test_a_mapping_sets_the_local_route() -> None:
    policy = LocalRoutePolicy.from_mapping({"kind": "llamafile", "hosts": ("localhost",)})
    assert policy == LocalRoutePolicy(kind="llamafile", hosts=frozenset({"localhost"}))


def test_policies_are_frozen() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        BodyPolicy().max_bytes = 5  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        LocalRoutePolicy().kind = "x"  # type: ignore[misc]


@pytest.mark.parametrize(
    "mapping",
    [
        {"max_bytes": 0},
        {"max_bytes": -1},
        {"max_bytes": 1.5},
        {"max_bytes": True},
        {"max_bytes": "10"},
        {"media_types": []},
        {"media_types": "application/json"},
        {"media_types": [""]},
        {"media_types": [3]},
    ],
)
def test_a_bad_body_policy_is_refused(mapping: dict[str, object]) -> None:
    with pytest.raises(BadSecureConfig) as error:
        BodyPolicy.from_mapping(mapping)
    assert error.value.code == codes.BAD_CONFIG
    assert isinstance(error.value, SecureError)


@pytest.mark.parametrize(
    "mapping",
    [{"kind": ""}, {"kind": 3}, {"hosts": []}, {"hosts": "localhost"}, {"hosts": [""]}, {"hosts": [None]}],
)
def test_a_bad_local_route_is_refused(mapping: dict[str, object]) -> None:
    with pytest.raises(BadSecureConfig):
        LocalRoutePolicy.from_mapping(mapping)


def test_direct_construction_is_validated() -> None:
    with pytest.raises(BadSecureConfig):
        BodyPolicy(max_bytes=0)
    with pytest.raises(BadSecureConfig):
        LocalRoutePolicy(hosts=frozenset())


@pytest.mark.parametrize(
    "build",
    [
        lambda: BodyPolicy(media_types=frozenset({"Application/JSON"})),
        lambda: BodyPolicy(media_types=frozenset({" application/json"})),
        lambda: LocalRoutePolicy(hosts=frozenset({"LocalHost"})),
        lambda: LocalRoutePolicy(hosts=frozenset({"localhost "})),
        lambda: LocalRoutePolicy(kind=" ollama"),
    ],
)
@pytest.mark.req("R-M10")
def test_direct_construction_refuses_a_name_that_from_mapping_would_change(build: Callable[[], object]) -> None:
    with pytest.raises(BadSecureConfig):
        build()


@pytest.mark.req("R-M10")
def test_both_paths_give_the_same_policy() -> None:
    mapped = LocalRoutePolicy.from_mapping({"kind": " ollama ", "hosts": ["LocalHost "]})
    assert mapped == LocalRoutePolicy(kind="ollama", hosts=frozenset({"localhost"}))
    assert has_local_route("ollama", "localhost", mapped) is True
