"""Traces hold span names, model names, routes, times and codes. They never hold a prompt or an answer."""

from __future__ import annotations

import sys
from collections.abc import Mapping
from typing import IO

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

from kernel import Code, CodedError

TRACE_ENV = "REFGAP_TRACE"
CONSOLE = "console"
SERVICE = "refgap"
EXIT_BAD_TRACE_MODE = 2


class BadTraceMode(CodedError):
    code = Code.BAD_TRACE_MODE
    exit_code = EXIT_BAD_TRACE_MODE


def setup_tracing(env: Mapping[str, str], stream: IO[str] | None = None) -> TracerProvider | None:
    mode = env.get(TRACE_ENV, "").strip().lower()
    if not mode:
        return None
    if mode != CONSOLE:
        raise BadTraceMode
    provider = TracerProvider(resource=Resource.create({"service.name": SERVICE}))
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter(out=stream or sys.stderr)))
    return provider
