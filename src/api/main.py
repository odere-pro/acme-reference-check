from __future__ import annotations

import os
import sys

import uvicorn
from fastapi import FastAPI

from api.app import create_app
from api.care import BadCareTable
from api.guard import ApiAuthMissing, RemoteRouteRefused, TlsConfigRefused, require_tls
from api.server import BadServerConfig, ServerPolicy, load_server
from api.status import START_EXIT
from audit import AuditKeyMissing
from config import ConfigError, Settings
from kernel import Code
from observe import ObserveError, setup_logging

HOST = "127.0.0.1"
PORT = 8000
START_FAILED = "the API did not start"
MESSAGES = {
    Code.BAD_TLS_CONFIG: "set REFGAP_TLS_CERT and REFGAP_TLS_KEY both to files that exist, or both to empty",
    Code.API_AUTH_MISSING: "set the sign-on values, or REFGAP_AUTH_MODE=basic with a user and a password",
    Code.AUDIT_KEY_MISSING: "set AUDIT_HMAC_KEY and AUDIT_HMAC_KEY_ID",
}


def build(settings: Settings) -> FastAPI:
    return create_app(settings=settings)


def main() -> None:
    try:
        settings = Settings.from_env(os.environ)
        setup_logging(settings.log_level)
        tls = require_tls(settings)
        policy: ServerPolicy = load_server()
        app = build(settings)
    except (
        AuditKeyMissing,
        ApiAuthMissing,
        TlsConfigRefused,
        RemoteRouteRefused,
        BadCareTable,
        BadServerConfig,
        ObserveError,
        ConfigError,
    ) as error:
        print(f"{error.code}: {MESSAGES.get(Code(error.code), START_FAILED)}", file=sys.stderr)
        raise SystemExit(START_EXIT[Code(error.code)]) from None
    limits = policy.uvicorn()
    uvicorn.run(
        app,
        host=HOST,
        port=PORT,
        ssl_certfile=tls.cert or None,
        ssl_keyfile=tls.key or None,
        timeout_keep_alive=limits["timeout_keep_alive"],
        limit_concurrency=limits["limit_concurrency"],
        backlog=limits["backlog"],
    )
