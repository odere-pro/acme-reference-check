"""Traces hold span names, model names, routes, times and codes. They never hold a prompt or an answer."""

from __future__ import annotations

import sys
from typing import IO

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

from observe.config import ObserveConfig

SERVICE = "refgap"


def setup_tracing(mode: str, stream: IO[str] | None = None) -> TracerProvider | None:
    if not ObserveConfig.from_mapping({"trace_mode": mode}).trace_mode:
        return None
    provider = TracerProvider(resource=Resource.create({"service.name": SERVICE}))
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter(out=stream or sys.stderr)))
    return provider
