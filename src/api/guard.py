"""The local API sends referral text only to a model on this computer."""

from __future__ import annotations

from config import ModelsConfig

ROLE = "extract"
LOCAL_KIND = "ollama"
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
REMOTE_ROUTE_REFUSED = "remote_route_refused"


class RemoteRouteRefused(Exception):
    code = REMOTE_ROUTE_REFUSED
    exit_code = 2

    def __init__(self) -> None:
        super().__init__(self.code)


def refuse_remote(config: ModelsConfig, chain: str | None = None) -> None:
    """Each model of the chosen chain must be local. A chain with a cloud step stops the API."""
    if ROLE not in config.roles:
        raise RemoteRouteRefused
    for name in config.role_models(ROLE, chain):
        route = config.routes[config.models[name].route]
        if route.kind != LOCAL_KIND or route.host not in LOCAL_HOSTS:
            raise RemoteRouteRefused
