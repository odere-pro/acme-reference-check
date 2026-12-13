"""The local API sends referral text only to a model on this computer."""

from __future__ import annotations

from config import ModelsConfig

LOCAL_KIND = "ollama"
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
REMOTE_ROUTE_REFUSED = "remote_route_refused"


class RemoteRouteRefused(Exception):
    code = REMOTE_ROUTE_REFUSED
    exit_code = 2

    def __init__(self) -> None:
        super().__init__(self.code)


def refuse_remote(config: ModelsConfig, model: str) -> None:
    """The selected model must be local. A cloud model stops the API."""
    route = config.routes[config.models[model].route]
    if route.kind != LOCAL_KIND or route.host not in LOCAL_HOSTS:
        raise RemoteRouteRefused
