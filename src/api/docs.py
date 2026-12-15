from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from starlette.staticfiles import StaticFiles

SWAGGER_DIR = Path(__file__).with_name("swagger")
DOCS_ENV = "REFGAP_API_DOCS"
DOCS_ON = "on"
DOCS_PATH = "/docs"
STATIC_PATH = "/docs/static"
OPENAPI_PATH = "/openapi.json"
DOCS_PREFIXES = (DOCS_PATH, OPENAPI_PATH)


def docs_on(env: Mapping[str, str]) -> bool:
    return env.get(DOCS_ENV, "").strip().lower() == DOCS_ON


def openapi_url(on: bool) -> str | None:
    return OPENAPI_PATH if on else None


def mount_docs(app: FastAPI, folder: Path = SWAGGER_DIR) -> None:
    page = (folder / "docs.html").read_text(encoding="utf-8")
    app.mount(STATIC_PATH, StaticFiles(directory=folder), name="swagger")

    @app.get(DOCS_PATH, include_in_schema=False)
    def docs() -> HTMLResponse:
        return HTMLResponse(page)
