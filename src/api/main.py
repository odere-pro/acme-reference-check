from __future__ import annotations

import os
import sys

import uvicorn
from fastapi import FastAPI

from api.app import create_app
from api.care import BadCareTable
from api.guard import ApiAuthMissing, RemoteRouteRefused, TlsConfigRefused, require_tls
from api.status import START_EXIT
from audit import AuditKeyMissing
from config import ConfigError, Settings
from kernel import Code
from observe import ObserveError, setup_logging

HOST = "127.0.0.1"
PORT = 8000


def build(settings: Settings) -> FastAPI:
    return create_app(settings=settings)


def main() -> None:
    try:
        settings = Settings.from_env(os.environ)
        setup_logging(settings.log_level)
        tls = require_tls(settings)
        app = build(settings)
    except (
        AuditKeyMissing,
        ApiAuthMissing,
        TlsConfigRefused,
        RemoteRouteRefused,
        BadCareTable,
        ObserveError,
        ConfigError,
    ) as error:
        print(error.code, file=sys.stderr)
        raise SystemExit(START_EXIT[Code(error.code)]) from None
    uvicorn.run(app, host=HOST, port=PORT, ssl_certfile=tls.cert or None, ssl_keyfile=tls.key or None)
