"""Traces hold span names, model names, routes, times and codes. They never hold a prompt or an answer."""

from __future__ import annotations

import sys
from collections.abc import Mapping
from typing import IO

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

TRACE_ENV = "REFGAP_TRACE"
CONSOLE = "console"
SERVICE = "refgap"
EXIT_BAD_TRACE_MODE = 2


class BadTraceMode(Exception):
    code = "bad_trace_mode"
    exit_code = EXIT_BAD_TRACE_MODE

    def __init__(self) -> None:
        super().__init__(self.code)


def setup_tracing(env: Mapping[str, str], stream: IO[str] | None = None) -> TracerProvider | None:
    mode = env.get(TRACE_ENV, "").strip().lower()
    if not mode:
        return None
    if mode != CONSOLE:
        raise BadTraceMode
    provider = TracerProvider(resource=Resource.create({"service.name": SERVICE}))
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter(out=stream or sys.stderr)))
    return provider
