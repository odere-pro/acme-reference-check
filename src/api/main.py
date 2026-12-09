from __future__ import annotations

import sys

import uvicorn
from fastapi import FastAPI

from api.app import create_app
from api.guard import RemoteRouteRefused
from audit import AuditKeyMissing
from config import ConfigError

HOST = "127.0.0.1"
PORT = 8000
EXIT_BAD_CONFIG = 2


def build() -> FastAPI:
    return create_app()


def main() -> None:
    try:
        app = build()
    except (AuditKeyMissing, RemoteRouteRefused) as error:
        print(error.code, file=sys.stderr)
        raise SystemExit(error.exit_code) from None
    except ConfigError as error:
        print(error.code, file=sys.stderr)
        raise SystemExit(EXIT_BAD_CONFIG) from None
    uvicorn.run(app, host=HOST, port=PORT)
