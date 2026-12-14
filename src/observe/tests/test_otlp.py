from collections.abc import Iterator

import pytest
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from observe import BadMetricsMode, BadTraceMode, MetricRow, ObserveConfig, setup_metrics, setup_tracing, stop_metrics

pytestmark = pytest.mark.req("R-M10")

ENDPOINT = "collector.test:4318"
TABLE = {"model_call": MetricRow(labels=("model", "outcome"), histogram="ms")}


@pytest.fixture(autouse=True)
def _no_meter_after_a_test() -> Iterator[None]:
    yield
    stop_metrics()


def test_otlp_metrics_without_an_endpoint_stops_the_start() -> None:
    with pytest.raises(BadMetricsMode):
        setup_metrics("otlp", TABLE)


def test_otlp_trace_without_an_endpoint_stops_the_start() -> None:
    with pytest.raises(BadTraceMode):
        setup_tracing("otlp")


def test_otlp_metrics_with_an_endpoint_uses_the_otlp_exporter() -> None:
    provider = setup_metrics("otlp", TABLE, endpoint=ENDPOINT)
    assert provider is not None
    readers = provider._metric_readers
    assert len(readers) == 1
    assert isinstance(readers[0], PeriodicExportingMetricReader)
    exporter = readers[0]._exporter
    assert isinstance(exporter, OTLPMetricExporter)
    assert exporter._endpoint == f"{ENDPOINT}/v1/metrics"


def test_otlp_trace_with_an_endpoint_uses_the_otlp_exporter() -> None:
    provider = setup_tracing("otlp", endpoint=ENDPOINT)
    assert provider is not None
    processors = provider._active_span_processor._span_processors
    assert len(processors) == 1
    assert isinstance(processors[0], BatchSpanProcessor)
    exporter = processors[0].span_exporter
    assert isinstance(exporter, OTLPSpanExporter)
    assert exporter._endpoint == f"{ENDPOINT}/v1/traces"
    provider.shutdown()


def test_an_endpoint_without_otlp_keeps_the_console_or_off_mode() -> None:
    assert ObserveConfig.from_mapping({"trace_mode": "", "otlp_endpoint": ENDPOINT}).trace_mode == ""
    assert setup_tracing("", endpoint=ENDPOINT) is None


def test_an_endpoint_with_a_trailing_slash_gives_one_path() -> None:
    config = ObserveConfig.from_mapping({"metrics_mode": "OTLP", "otlp_endpoint": f" {ENDPOINT}/ "})
    assert (config.metrics_mode, config.otlp_endpoint) == ("otlp", ENDPOINT)
