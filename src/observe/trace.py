from __future__ import annotations

import sys
from typing import IO

from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import SpanProcessor, TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor

from observe.config import OTLP, ObserveConfig

SERVICE = "refgap"
TRACES_PATH = "/v1/traces"


def setup_tracing(mode: str, stream: IO[str] | None = None, endpoint: str = "") -> TracerProvider | None:
    config = ObserveConfig.from_mapping({"trace_mode": mode, "otlp_endpoint": endpoint})
    if not config.trace_mode:
        return None
    processor: SpanProcessor = (
        BatchSpanProcessor(OTLPSpanExporter(endpoint=config.otlp_endpoint + TRACES_PATH))
        if config.trace_mode == OTLP
        else SimpleSpanProcessor(ConsoleSpanExporter(out=stream or sys.stderr))
    )
    provider = TracerProvider(resource=Resource.create({"service.name": SERVICE}))
    provider.add_span_processor(processor)
    return provider
