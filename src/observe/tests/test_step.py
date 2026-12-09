import io
import json
from collections.abc import Callable

import pytest
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from observe import model_step, setup_logging

pytestmark = pytest.mark.req("R-M10")

MODEL = "local/x"
ROUTE = "local"


class Fault(Exception):
    code = "time_out"


class Other(Exception):
    pass


class StepClock:
    def __init__(self, *readings: float) -> None:
        self.readings = list(readings)

    def __call__(self) -> float:
        return self.readings.pop(0)


def _tracer() -> tuple[TracerProvider, InMemorySpanExporter]:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    return provider, exporter


def _lines(stream: io.StringIO) -> list[dict[str, object]]:
    return [{k: v for k, v in json.loads(line).items() if k != "ts"} for line in stream.getvalue().splitlines()]


def _run(call: Callable[[], str], provider: TracerProvider, stream: io.StringIO) -> str:
    setup_logging("info", stream)
    return model_step(provider.get_tracer("t"), MODEL, ROUTE, call, (Fault,), StepClock(1.0, 1.25))


def test_a_good_call_gives_the_answer_one_span_and_one_event() -> None:
    provider, exporter = _tracer()
    stream = io.StringIO()
    assert _run(lambda: "answer", provider, stream) == "answer"
    spans = exporter.get_finished_spans()
    assert [(s.name, dict(s.attributes or {})) for s in spans] == [
        ("model_step", {"model": MODEL, "route": ROUTE, "outcome": "ok"})
    ]
    assert _lines(stream) == [
        {
            "level": "info",
            "event": "model_call",
            "model": MODEL,
            "route": ROUTE,
            "ms": 250,
            "outcome": "ok",
            "in_tokens": 0,
            "out_tokens": 0,
        }
    ]


def test_a_coded_fault_sets_its_code_and_raises() -> None:
    provider, exporter = _tracer()
    stream = io.StringIO()

    def fail() -> str:
        raise Fault

    with pytest.raises(Fault):
        _run(fail, provider, stream)
    assert dict(exporter.get_finished_spans()[0].attributes or {})["outcome"] == "time_out"
    assert _lines(stream)[0]["outcome"] == "time_out"


def test_a_fault_off_the_list_keeps_the_ok_outcome() -> None:
    provider, exporter = _tracer()
    stream = io.StringIO()

    def fail() -> str:
        raise Other

    with pytest.raises(Other):
        _run(fail, provider, stream)
    assert dict(exporter.get_finished_spans()[0].attributes or {})["outcome"] == "ok"
    assert [line["event"] for line in _lines(stream)] == ["model_call"]


@pytest.mark.req("R-S2")
def test_the_counts_of_the_answer_go_into_the_event() -> None:
    provider, _ = _tracer()
    stream = io.StringIO()
    setup_logging("info", stream)
    model_step(
        provider.get_tracer("t"), MODEL, ROUTE, lambda: "answer", (Fault,), StepClock(1.0, 1.25), lambda _: (120, 30)
    )
    assert [(line["in_tokens"], line["out_tokens"]) for line in _lines(stream)] == [(120, 30)]
