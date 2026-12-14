from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from secure.errors import BadSecureConfig

DEFAULT_MAX_BODY_BYTES = 1_048_576
DEFAULT_MEDIA_TYPES = frozenset({"application/fhir+json", "application/json"})
DEFAULT_LOCAL_KIND = "ollama"
DEFAULT_LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})


def _is_count(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _is_name(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _clean(name: str) -> str:
    return name.strip().lower()


def _is_clean(value: object) -> bool:
    return isinstance(value, str) and bool(value) and value == _clean(value)


def _names(value: object, default: frozenset[str]) -> frozenset[str]:
    if value is None:
        return default
    if isinstance(value, str) or not isinstance(value, list | tuple | set | frozenset):
        raise BadSecureConfig
    if not all(_is_name(item) for item in value):
        raise BadSecureConfig
    return frozenset(_clean(str(item)) for item in value)


def _check_names(names: frozenset[str]) -> None:
    if not names or not all(_is_clean(name) for name in names):
        raise BadSecureConfig


@dataclass(frozen=True)
class BodyPolicy:
    max_bytes: int = DEFAULT_MAX_BODY_BYTES
    media_types: frozenset[str] = DEFAULT_MEDIA_TYPES

    def __post_init__(self) -> None:
        if not _is_count(self.max_bytes):
            raise BadSecureConfig
        _check_names(self.media_types)

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> BodyPolicy:
        size = mapping.get("max_bytes", DEFAULT_MAX_BODY_BYTES)
        if not isinstance(size, int) or not _is_count(size):
            raise BadSecureConfig
        return cls(max_bytes=size, media_types=_names(mapping.get("media_types"), DEFAULT_MEDIA_TYPES))


@dataclass(frozen=True)
class LocalRoutePolicy:
    kind: str = DEFAULT_LOCAL_KIND
    hosts: frozenset[str] = DEFAULT_LOCAL_HOSTS

    def __post_init__(self) -> None:
        if not _is_clean(self.kind):
            raise BadSecureConfig
        _check_names(self.hosts)

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> LocalRoutePolicy:
        kind = mapping.get("kind", DEFAULT_LOCAL_KIND)
        if not isinstance(kind, str) or not _is_name(kind):
            raise BadSecureConfig
        return cls(kind=_clean(kind), hosts=_names(mapping.get("hosts"), DEFAULT_LOCAL_HOSTS))


DEFAULT_BODY = BodyPolicy()
DEFAULT_LOCAL_ROUTE = LocalRoutePolicy()
