"""The local API sends referral text only to a model on this computer."""

from __future__ import annotations

from config import ModelsConfig
from kernel import Code, CodedError
from secure import has_local_route

REMOTE_ROUTE_REFUSED = Code.REMOTE_ROUTE_REFUSED


class RemoteRouteRefused(CodedError):
    code = Code.REMOTE_ROUTE_REFUSED


def refuse_remote(config: ModelsConfig, model: str) -> None:
    """The selected model must be local. A cloud model stops the API."""
    route = config.routes[config.models[model].route]
    if not has_local_route(route.kind, route.host):
        raise RemoteRouteRefused
