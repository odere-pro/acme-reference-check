from __future__ import annotations

from secure.config import (
    DEFAULT_BODY,
    DEFAULT_GATEWAY_ROUTE,
    DEFAULT_LOCAL_ROUTE,
    BodyPolicy,
    GatewayRoutePolicy,
    LocalRoutePolicy,
)


def has_local_route(kind: str, host: str, policy: LocalRoutePolicy = DEFAULT_LOCAL_ROUTE) -> bool:
    return kind == policy.kind and host in policy.hosts


def has_gateway_route(kind: str, host: str, policy: GatewayRoutePolicy = DEFAULT_GATEWAY_ROUTE) -> bool:
    return kind == policy.kind and host.lower() in policy.hosts


def allowed_host(host: str, allowed: frozenset[str]) -> bool:
    return host in allowed


def media_type_ok(content_type: str, policy: BodyPolicy = DEFAULT_BODY) -> bool:
    return content_type.split(";")[0].strip().lower() in policy.media_types


def size_ok(size: int, policy: BodyPolicy = DEFAULT_BODY) -> bool:
    return size <= policy.max_bytes
