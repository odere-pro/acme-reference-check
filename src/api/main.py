from __future__ import annotations

import os
import sys

import uvicorn
from fastapi import FastAPI

from api.app import create_app
from api.guard import RemoteRouteRefused
from audit import AuditKeyMissing
from config import ConfigError, Settings
from observe import BadLogLevel, BadTraceMode, setup_logging

HOST = "127.0.0.1"
PORT = 8000
EXIT_BAD_CONFIG = 2


def build(settings: Settings) -> FastAPI:
    return create_app(settings=settings)


def main() -> None:
    try:
        settings = Settings.from_env(os.environ)
        setup_logging(settings.log_level)
        app = build(settings)
    except (AuditKeyMissing, RemoteRouteRefused, BadLogLevel, BadTraceMode) as error:
        print(error.code, file=sys.stderr)
        raise SystemExit(error.exit_code) from None
    except ConfigError as error:
        print(error.code, file=sys.stderr)
        raise SystemExit(EXIT_BAD_CONFIG) from None
    uvicorn.run(app, host=HOST, port=PORT)
