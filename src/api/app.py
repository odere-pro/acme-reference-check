"""The local API runs one check per request and writes one audit line. An error holds no request text."""

from __future__ import annotations

import os
import tempfile
from collections.abc import Mapping
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from api.examples import EXAMPLES_DIR, request_body
from api.guard import refuse_remote
from api.intake import Refused, check_length, check_media_type, check_size, decode, read
from audit import DEFAULT_PATH, AuditLine, AuditSink, AuditWriteFailed, FileAuditSink, audit_key
from bundle import BAD_BUNDLE
from config import MODELS_PATH, Settings, load_models, pick_model
from gateway import ClientFactory
from gateway.clients import real_factory
from kernel import SYSTEM_CLOCK, Clock, Code
from observe import setup_tracing
from pipeline import Deps, check, preflight, render
from pipeline.trail import check_line, failure_line, record
from rules import Rules, load_rules

USER = "api-user"
INTERNAL_ERROR = Code.INTERNAL_ERROR
AUDIT_UNAVAILABLE = Code.AUDIT_UNAVAILABLE
FHIR_JSON = "application/fhir+json"
HTTP_CODES = {404: Code.NOT_FOUND, 405: Code.METHOD_NOT_ALLOWED}
TITLE = "refgap: referral check (local test API)"
SUMMARY = "Lists what a draft GP referral misses, with evidence. Synthetic data only. Local model only."


def _ms(clock: Clock, started: float) -> int:
    return int((clock.monotonic() - started) * 1000)


def _headers(line: AuditLine) -> dict[str, str]:
    return {"X-Request-ID": line.request_id, "Server-Timing": f"check;dur={line.latency_ms}"}


async def _body(request: Request) -> bytes:
    chunks: list[bytes] = []
    size = 0
    async for chunk in request.stream():
        size += len(chunk)
        check_size(size)
        chunks.append(chunk)
    return b"".join(chunks)


def _freeze(models: Path) -> Path:
    frozen = Path(tempfile.mkdtemp(prefix="refgap-api-")) / "models.yaml"
    frozen.write_bytes(models.read_bytes())
    return frozen


class Checker:
    def __init__(self, deps: Deps, rules: Rules, key: bytes, audit: AuditSink) -> None:
        self.deps = deps
        self.rules = rules
        self.key = key
        self.audit = audit

    async def _answer(self, request: Request, started: float) -> tuple[Response, AuditLine]:
        try:
            check_media_type(request.headers.get("content-type", ""))
            check_length(request.headers.get("content-length"))
            referral = read(decode(await _body(request)))
        except Refused as error:
            line = failure_line(BAD_BUNDLE, self.key, USER, _ms(self.deps.clock, started), self.deps.clock.now())
            return JSONResponse(error.body(), status_code=error.status, headers=_headers(line)), line
        checked = await run_in_threadpool(check, referral, self.rules, self.deps)
        text = render(checked.output)
        line = check_line(checked, self.key, USER, text, _ms(self.deps.clock, started), self.deps.clock.now())
        return Response(text, media_type=FHIR_JSON, headers=_headers(line)), line

    async def __call__(self, request: Request) -> Response:
        """The response goes out only after its audit line is written. A failed audit write gives 503."""
        started = self.deps.clock.monotonic()
        try:
            response, line = await self._answer(request, started)
        except Exception:
            line = failure_line(INTERNAL_ERROR, self.key, USER, _ms(self.deps.clock, started), self.deps.clock.now())
            response = JSONResponse({"error_code": INTERNAL_ERROR}, status_code=500, headers=_headers(line))
        try:
            record(line, self.audit)
        except AuditWriteFailed:
            return JSONResponse({"error_code": AUDIT_UNAVAILABLE}, status_code=503, headers=_headers(line))
        return response


def _codes_only(app: FastAPI) -> None:
    async def http_error(request: Request, exc: Exception) -> Response:
        status = exc.status_code if isinstance(exc, HTTPException) else 400
        return JSONResponse({"error_code": HTTP_CODES.get(status, Code.HTTP_ERROR)}, status_code=status)

    async def bad_request(request: Request, exc: Exception) -> Response:
        return JSONResponse({"error_code": Code.BAD_REQUEST}, status_code=422)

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
    clock: Clock = SYSTEM_CLOCK,
    settings: Settings | None = None,
) -> FastAPI:
    settings = settings or Settings.from_env(os.environ if env is None else env)
    key = audit_key(settings.audit_key)
    frozen = _freeze(models)
    route, model = settings.provider, settings.model
    config = load_models(frozen)
    refuse_remote(config, pick_model(config, route, model))
    provider = setup_tracing(settings.trace_mode)
    deps = Deps(
        factory or real_factory(settings.keys, provider),
        models=frozen,
        provider=route,
        model=model,
        tracer_provider=provider,
        clock=clock,
    )
    preflight(deps, settings.keys)
    checker = Checker(deps, load_rules(deps.checklist), key, FileAuditSink(audit))
    app = FastAPI(title=TITLE, summary=SUMMARY)
    _codes_only(app)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": Code.OK}

    @app.post("/v1/check", response_model=None, openapi_extra=request_body(examples))
    async def check_referral(request: Request) -> Response:
        return await checker(request)

    return app
