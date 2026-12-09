"""The local API runs one check per request and writes one audit line. A response never holds referral text."""

from __future__ import annotations

import os
import time
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from api.examples import EXAMPLES_DIR, request_body
from api.guard import refuse_remote
from api.intake import Refused, check_length, check_media_type, decode, read
from audit import DEFAULT_PATH, AuditLine, audit_key, write_line
from bundle import BAD_BUNDLE
from config import MODELS_PATH, load_models
from gateway import ClientFactory
from gateway.clients import real_factory
from pipeline import Deps, check, render
from pipeline.trail import check_line, failure_line
from rules import Rules, load_rules

USER = "api-user"
INTERNAL_ERROR = "error"
FHIR_JSON = "application/fhir+json"
HTTP_CODES = {404: "not_found", 405: "method_not_allowed"}
TITLE = "refgap: referral check (local test API)"
SUMMARY = "Lists what a draft GP referral misses, with evidence. Synthetic data only. Local model only."


def _now() -> datetime:
    return datetime.now(UTC)


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def _headers(line: AuditLine) -> dict[str, str]:
    return {"X-Request-ID": line.request_id, "Server-Timing": f"check;dur={line.latency_ms}"}


class Checker:
    def __init__(self, deps: Deps, rules: Rules, key: bytes, audit: Path) -> None:
        self.deps = deps
        self.rules = rules
        self.key = key
        self.audit = audit

    async def _answer(self, request: Request, started: float) -> tuple[Response, AuditLine]:
        try:
            check_media_type(request.headers.get("content-type", ""))
            check_length(request.headers.get("content-length"))
            referral = read(decode(await request.body()))
        except Refused as error:
            line = failure_line(BAD_BUNDLE, self.key, USER, _ms(started), _now())
            return JSONResponse(error.body(), status_code=error.status, headers=_headers(line)), line
        checked = await run_in_threadpool(check, referral, self.rules, self.deps)
        text = render(checked.output)
        line = check_line(checked, self.key, USER, text, _ms(started), _now())
        return Response(text, media_type=FHIR_JSON, headers=_headers(line)), line

    async def __call__(self, request: Request) -> Response:
        started = time.monotonic()
        line: AuditLine | None = None
        try:
            response, line = await self._answer(request, started)
            return response
        finally:
            write_line(line or failure_line(INTERNAL_ERROR, self.key, USER, _ms(started), _now()), self.audit)


def _codes_only(app: FastAPI) -> None:
    async def http_error(request: Request, exc: Exception) -> Response:
        status = exc.status_code if isinstance(exc, HTTPException) else 400
        return JSONResponse({"error_code": HTTP_CODES.get(status, "http_error")}, status_code=status)

    async def bad_request(request: Request, exc: Exception) -> Response:
        return JSONResponse({"error_code": "bad_request"}, status_code=422)

    async def internal(request: Request, exc: Exception) -> Response:
        return JSONResponse({"error_code": INTERNAL_ERROR}, status_code=500)

    app.add_exception_handler(HTTPException, http_error)
    app.add_exception_handler(RequestValidationError, bad_request)
    app.add_exception_handler(Exception, internal)


def create_app(
    factory: ClientFactory | None = None,
    env: Mapping[str, str] | None = None,
    models: Path = MODELS_PATH,
    audit: Path = DEFAULT_PATH,
    examples: Path = EXAMPLES_DIR,
) -> FastAPI:
    environ = os.environ if env is None else env
    key = audit_key(environ)
    refuse_remote(load_models(models))
    deps = Deps(factory or real_factory(environ), models=models)
    checker = Checker(deps, load_rules(deps.checklist), key, audit)
    app = FastAPI(title=TITLE, summary=SUMMARY)
    _codes_only(app)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/v1/check", response_model=None, openapi_extra=request_body(examples))
    async def check_referral(request: Request) -> Response:
        return await checker(request)

    return app
