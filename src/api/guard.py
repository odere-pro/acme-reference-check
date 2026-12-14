"""The local API sends referral text only to a model on this computer."""

from __future__ import annotations

from config import ModelsConfig, Settings
from kernel import Code, CodedError
from secure import BadSecureConfig, BadTlsConfig, BasicAuth, TlsConfig, has_local_route

REMOTE_ROUTE_REFUSED = Code.REMOTE_ROUTE_REFUSED


class RemoteRouteRefused(CodedError):
    code = Code.REMOTE_ROUTE_REFUSED


class ApiAuthMissing(CodedError):
    code = Code.API_AUTH_MISSING


def require_credential(settings: Settings) -> BasicAuth:
    try:
        return BasicAuth(settings.api_user, settings.api_password)
    except BadSecureConfig:
        raise ApiAuthMissing from None


class TlsConfigRefused(CodedError):
    code = Code.BAD_TLS_CONFIG


def require_tls(settings: Settings) -> TlsConfig:
    try:
        return TlsConfig(settings.tls_cert, settings.tls_key)
    except BadTlsConfig:
        raise TlsConfigRefused from None


def refuse_remote(config: ModelsConfig, model: str) -> None:
    """The selected model must be local. A cloud model stops the API."""
    route = config.routes[config.models[model].route]
    if not has_local_route(route.kind, route.host):
        raise RemoteRouteRefused
