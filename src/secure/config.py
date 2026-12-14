from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from secure.errors import BadSecureConfig, BadTlsConfig

DEFAULT_MAX_BODY_BYTES = 1_048_576
DEFAULT_MEDIA_TYPES = frozenset({"application/fhir+json", "application/json"})
DEFAULT_LOCAL_KIND = "ollama"
DEFAULT_LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
DEFAULT_GATEWAY_KIND = "openai_compatible"
DEFAULT_GATEWAY_HOSTS = frozenset({"ai-gateway.acme.example"})


def _is_count(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _is_name(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _names(value: object, default: frozenset[str]) -> frozenset[str]:
    if value is None:
        return default
    if isinstance(value, str) or not isinstance(value, list | tuple | set | frozenset):
        raise BadSecureConfig
    if not all(_is_name(item) for item in value):
        raise BadSecureConfig
    return frozenset(value)


def _clean_names(names: frozenset[str]) -> frozenset[str]:
    if not names or not all(_is_name(name) for name in names):
        raise BadSecureConfig
    return frozenset(name.strip().lower() for name in names)


@dataclass(frozen=True)
class BodyPolicy:
    max_bytes: int = DEFAULT_MAX_BODY_BYTES
    media_types: frozenset[str] = DEFAULT_MEDIA_TYPES

    def __post_init__(self) -> None:
        if not _is_count(self.max_bytes):
            raise BadSecureConfig
        object.__setattr__(self, "media_types", _clean_names(self.media_types))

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
        if not _is_name(self.kind):
            raise BadSecureConfig
        object.__setattr__(self, "kind", self.kind.strip())
        object.__setattr__(self, "hosts", _clean_names(self.hosts))

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> LocalRoutePolicy:
        kind = mapping.get("kind", DEFAULT_LOCAL_KIND)
        if not isinstance(kind, str) or not _is_name(kind):
            raise BadSecureConfig
        return cls(kind=kind, hosts=_names(mapping.get("hosts"), DEFAULT_LOCAL_HOSTS))


@dataclass(frozen=True)
class GatewayRoutePolicy:
    kind: str = DEFAULT_GATEWAY_KIND
    hosts: frozenset[str] = DEFAULT_GATEWAY_HOSTS

    def __post_init__(self) -> None:
        if not _is_name(self.kind):
            raise BadSecureConfig
        object.__setattr__(self, "kind", self.kind.strip())
        object.__setattr__(self, "hosts", _clean_names(self.hosts))


DEFAULT_GATEWAY_ROUTE = GatewayRoutePolicy()


def _path(value: object) -> str:
    if not isinstance(value, str):
        raise BadTlsConfig
    return value.strip()


@dataclass(frozen=True)
class TlsConfig:
    cert: str = ""
    key: str = ""

    def __post_init__(self) -> None:
        cert, key = _path(self.cert), _path(self.key)
        if bool(cert) != bool(key):
            raise BadTlsConfig
        object.__setattr__(self, "cert", cert)
        object.__setattr__(self, "key", key)

    @property
    def enabled(self) -> bool:
        return bool(self.cert)

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> TlsConfig:
        return cls(cert=_path(mapping.get("cert", "")), key=_path(mapping.get("key", "")))


DEFAULT_BODY = BodyPolicy()
DEFAULT_LOCAL_ROUTE = LocalRoutePolicy()
