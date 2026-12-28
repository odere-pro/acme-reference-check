from __future__ import annotations

import logging
import os
from collections.abc import Callable, Mapping
from dataclasses import replace
from functools import partial
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from api.care import CARE_PATH, CareTable, load_care
from api.contract import CHECK_ANSWERS, FEEDBACK_ANSWERS, READY_ANSWERS, FhirResponse
from api.docs import DOCS_PREFIXES, docs_on, mount_docs, openapi_url
from api.examples import EXAMPLES_DIR, request_body
from api.feedback import FEEDBACK_PATH, FeedbackIn, FileFeedbackSink, record_feedback
from api.guard import refuse_remote, require_access
from api.intake import check_length, check_media_type, check_size, decode, read
from api.server import SERVER_PATH, ServerPolicy, load_server
from api.status import HTTP_STATUS
from audit import AuditLine, audit_key, audit_sink
from bundle import Referral
from config import MODELS_PATH, DigestSource, Settings, breaker_policy, limit_policy, load_models, resolve
from config.files import load_prompt, load_rules
from gateway import ClientFactory
from gateway.clients import real_digests, real_factory
from kernel import SYSTEM_CLOCK, CheckState, Clock, Code
from observe import event, setup_metrics, setup_tracing
from pipeline.service import (
    METRICS_TABLE,
    Deps,
    Outcome,
    Trail,
    breaker_event,
    failed,
    is_ready,
    preflight,
    run,
    warm_up,
)
from resilience import Breakers, Slots
from rules import CHECKLIST_PATH
from secure import BasicAuth, BasicAuthMiddleware, Throttle
from secure.bucket import RateLimitMiddleware, TokenBucket
from secure.headers import SecurityHeadersMiddleware
from secure.token import CLAIMS_KEY, BearerAuth, BearerMiddleware

USER = "api-user"
HEALTH_PATH = "/health"
READY_PATH = "/ready"
OPEN_PATHS = frozenset({HEALTH_PATH, READY_PATH})
INTERNAL_ERROR = Code.INTERNAL_ERROR
AUDIT_UNAVAILABLE = Code.AUDIT_UNAVAILABLE
HTTP_CODES = {404: Code.NOT_FOUND, 405: Code.METHOD_NOT_ALLOWED}
TITLE = "refgap: referral check (local test API)"
SUMMARY = "Lists what a draft GP referral misses, with evidence. Synthetic data only. Local model only."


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


async def _read(request: Request) -> bytes | Exception:
    try:
        check_media_type(request.headers.get("content-type", ""))
        check_length(request.headers.get("content-length"))
        return await _body(request)
    except Exception as error:
        return error


def _load(body: bytes | Exception, deps: Deps, care: Callable[[str], None]) -> tuple[Referral, Deps]:
    if isinstance(body, Exception):
        raise body
    referral = read(decode(body))
    care(referral.patient_ref)
    return referral, deps


def _claims(request: Request) -> Mapping[str, object] | None:
    state = request.scope.get("state") or {}
    claims = state.get(CLAIMS_KEY)
    return claims if isinstance(claims, Mapping) else None


def _user(request: Request) -> str:
    claims = _claims(request)
    return str(claims["sub"]) if claims is not None else USER


def _any_patient(patient_ref: str) -> None:
    return None


def _response(outcome: Outcome) -> Response:
    headers = _headers(outcome.line)
    if isinstance(outcome.result, CheckState):
        return FhirResponse(outcome.text, headers=headers)
    public = AUDIT_UNAVAILABLE if outcome.result is Code.AUDIT_WRITE_FAILED else outcome.result
    body = {**outcome.body(), "error_code": str(public)}
    return JSONResponse(body, status_code=HTTP_STATUS[outcome.result], headers=headers)


class Checker:
    def __init__(self, deps: Deps, trail: Trail, care: CareTable) -> None:
        self.deps = deps
        self.trail = trail
        self.care = care

    async def __call__(self, request: Request) -> Response:
        started = self.trail.clock.monotonic()
        body = await _read(request)
        claims = _claims(request)
        trail = replace(self.trail, user=_user(request))
        care = _any_patient if claims is None else partial(self.care.require, claims)
        outcome = await run_in_threadpool(run, partial(_load, body, self.deps, care), trail, started)
        return _response(outcome)


def _warm_up(deps: Deps) -> bool:
    try:
        return warm_up(deps)
    except Exception as error:
        event("check_error", logging.ERROR, error_type=type(error).__name__)
        return False


def refused(reason: str) -> None:
    event(Code.UNAUTHORIZED, logging.WARNING, reason=reason)


def limited(reason: str) -> None:
    event(Code.RATE_LIMITED, logging.WARNING)


class Readiness:
    def __init__(self, deps: Deps, policy: ServerPolicy, clock: Clock) -> None:
        self.deps = deps
        self.retry_s = policy.ready_retry_s
        self.clock = clock
        self.last = clock.monotonic()
        self.warmed = _warm_up(deps)

    def __call__(self) -> bool:
        now = self.clock.monotonic()
        if not self.warmed and now - self.last >= self.retry_s:
            self.last = now
            self.warmed = _warm_up(self.deps)
        return is_ready(self.deps, self.warmed)


def _guard(app: FastAPI, auth: BasicAuth | BearerAuth, clock: Clock) -> None:
    if isinstance(auth, BearerAuth):
        app.add_middleware(BearerMiddleware, auth=auth, on_refuse=refused, open_paths=OPEN_PATHS)
        return
    throttle = Throttle(clock.monotonic)
    app.add_middleware(BasicAuthMiddleware, auth=auth, on_refuse=refused, open_paths=OPEN_PATHS, throttle=throttle)


def _codes_only(app: FastAPI, trail: Trail) -> None:
    async def http_error(request: Request, exc: Exception) -> Response:
        status = exc.status_code if isinstance(exc, HTTPException) else HTTP_STATUS[Code.HTTP_ERROR]
        return JSONResponse({"error_code": HTTP_CODES.get(status, Code.HTTP_ERROR)}, status_code=status)

    async def bad_request(request: Request, exc: Exception) -> Response:
        return JSONResponse({"error_code": Code.BAD_REQUEST}, status_code=HTTP_STATUS[Code.BAD_REQUEST])

    async def internal(request: Request, exc: Exception) -> Response:
        outcome = await run_in_threadpool(failed, trail, exc)
        status = HTTP_STATUS[INTERNAL_ERROR]
        return JSONResponse({"error_code": INTERNAL_ERROR}, status_code=status, headers=_headers(outcome.line))

    app.add_exception_handler(HTTPException, http_error)
    app.add_exception_handler(RequestValidationError, bad_request)
    app.add_exception_handler(Exception, internal)


def create_app(
    factory: ClientFactory | None = None,
    env: Mapping[str, str] | None = None,
    models: Path = MODELS_PATH,
    audit: Path | None = None,
    examples: Path = EXAMPLES_DIR,
    feedback: Path = FEEDBACK_PATH,
    care: Path = CARE_PATH,
    server: Path = SERVER_PATH,
    clock: Clock = SYSTEM_CLOCK,
    settings: Settings | None = None,
    digests: DigestSource | None = None,
) -> FastAPI:
    source = os.environ if env is None else env
    settings = settings or Settings.from_env(source)
    key = audit_key(settings.audit_key, settings.audit_key_id)
    auth = require_access(settings, source, lambda: clock.now().timestamp())
    config = load_models(models)
    run = resolve(config, settings)
    refuse_remote(config, run.model)
    provider = setup_tracing(settings.trace_mode, endpoint=settings.otlp_endpoint)
    setup_metrics(settings.metrics_mode, METRICS_TABLE, endpoint=settings.otlp_endpoint)
    deps = Deps(
        factory or real_factory(settings.keys, provider),
        config,
        load_rules(CHECKLIST_PATH),
        load_prompt(),
        run,
        tracer_provider=provider,
        clock=clock,
        breakers=Breakers(breaker_policy(config), clock, breaker_event),
        slots=Slots(limit_policy(config)),
        model_off=settings.model_off,
        digests=digests or real_digests(settings.keys),
    )
    preflight(deps, settings.keys)
    policy = load_server(server)
    readiness = Readiness(deps, policy, clock)
    trail = Trail(key, USER, audit_sink(audit), clock)
    checker = Checker(deps, trail, load_care(care))
    feedback_sink = FileFeedbackSink(feedback)
    names = frozenset(deps.rules.names())
    show_docs = docs_on(source)
    app = FastAPI(title=TITLE, summary=SUMMARY, docs_url=None, redoc_url=None, openapi_url=openapi_url(show_docs))
    if show_docs:
        mount_docs(app)
    _codes_only(app, trail)
    bucket = TokenBucket(policy.rate_per_minute / 60, policy.burst, clock.monotonic)
    app.add_middleware(RateLimitMiddleware, bucket=bucket, on_refuse=limited, open_paths=OPEN_PATHS)
    _guard(app, auth, clock)
    app.add_middleware(SecurityHeadersMiddleware, docs_prefixes=DOCS_PREFIXES)

    @app.get(HEALTH_PATH, summary="Tell that the server runs")
    def health() -> dict[str, str]:
        return {"status": Code.OK}

    @app.get(READY_PATH, response_model=None, summary="Tell that the model can answer a check", responses=READY_ANSWERS)
    def ready() -> Response:
        if readiness():
            return JSONResponse({"status": Code.OK})
        status = HTTP_STATUS[Code.MODEL_NOT_READY]
        return JSONResponse({"error_code": Code.MODEL_NOT_READY}, status_code=status)

    @app.post(
        "/v1/check",
        response_model=None,
        response_class=FhirResponse,
        summary="Check one FHIR R4 Bundle and list the gaps",
        responses=CHECK_ANSWERS,
        openapi_extra=request_body(examples),
    )
    async def check_referral(request: Request) -> Response:
        return await checker(request)

    @app.post(
        "/v1/feedback",
        response_model=None,
        summary="Save one action of the GP on one finding",
        responses=FEEDBACK_ANSWERS,
    )
    def give_feedback(body: FeedbackIn, request: Request) -> Response:
        result = record_feedback(body, names, _user(request), clock.now(), feedback_sink)
        if result is Code.OK:
            return JSONResponse({"status": Code.OK})
        return JSONResponse({"error_code": result}, status_code=HTTP_STATUS[result])

    return app
