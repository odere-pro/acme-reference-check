from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from pathlib import Path

from config import ModelsConfig, Settings
from kernel import Code, CodedError
from secure import BadSecureConfig, BadTlsConfig, BasicAuth, TlsConfig, has_gateway_route, has_local_route
from secure.token import BearerAuth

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


BASIC_MODE = "basic"
AUTH_MODE_ENV = "REFGAP_AUTH_MODE"
OIDC_ISSUER_ENV = "REFGAP_OIDC_ISSUER"
OIDC_AUDIENCE_ENV = "REFGAP_OIDC_AUDIENCE"
OIDC_JWKS_ENV = "REFGAP_OIDC_JWKS"


def require_bearer(env: Mapping[str, str], now: Callable[[], float]) -> BearerAuth:
    path = env.get(OIDC_JWKS_ENV, "").strip()
    try:
        jwks = json.loads(Path(path).read_bytes()) if path else {}
        return BearerAuth(env.get(OIDC_ISSUER_ENV, "").strip(), env.get(OIDC_AUDIENCE_ENV, "").strip(), jwks, now)
    except (OSError, ValueError, BadSecureConfig):
        raise ApiAuthMissing from None


def require_access(settings: Settings, env: Mapping[str, str], now: Callable[[], float]) -> BasicAuth | BearerAuth:
    if env.get(AUTH_MODE_ENV, "").strip().lower() == BASIC_MODE:
        return require_credential(settings)
    return require_bearer(env, now)


class TlsConfigRefused(CodedError):
    code = Code.BAD_TLS_CONFIG


def _readable(path: str) -> bool:
    try:
        with Path(path).open("rb"):
            return True
    except OSError:
        return False


def require_tls(settings: Settings) -> TlsConfig:
    try:
        tls = TlsConfig(settings.tls_cert, settings.tls_key)
    except BadTlsConfig:
        raise TlsConfigRefused from None
    if tls.enabled and not (_readable(tls.cert) and _readable(tls.key)):
        raise TlsConfigRefused
    return tls


def _evaluated(config: ModelsConfig, model: str) -> bool:
    record = config.models[model].eval
    return record is not None and record.result == "pass"


def refuse_remote(config: ModelsConfig, model: str) -> None:
    route = config.routes[config.models[model].route]
    if has_local_route(route.kind, route.host):
        return
    if not (has_gateway_route(route.kind, route.host) and _evaluated(config, model)):
        raise RemoteRouteRefused
