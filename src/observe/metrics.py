from __future__ import annotations

import sys
from collections.abc import Mapping
from dataclasses import dataclass
from typing import IO

from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.metrics import Counter, Histogram
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import ConsoleMetricExporter, MetricExporter, PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource

from observe.config import OTLP, ObserveConfig

SERVICE = "refgap"
PREFIX = "refgap."
EXPORT_EVERY_MS = 60_000
METRICS_PATH = "/v1/metrics"

Value = str | int | float | bool | None


@dataclass(frozen=True)
class MetricRow:
    labels: tuple[str, ...]
    histogram: str | None = None
    sums: tuple[str, ...] = ()


@dataclass(frozen=True)
class _Instruments:
    row: MetricRow
    counter: Counter
    histogram: Histogram | None
    sums: Mapping[str, Counter]


@dataclass(frozen=True)
class _Meters:
    provider: MeterProvider
    instruments: Mapping[str, _Instruments]


_active: list[_Meters] = []


def _instruments(provider: MeterProvider, table: Mapping[str, MetricRow]) -> dict[str, _Instruments]:
    meter = provider.get_meter(SERVICE)
    made: dict[str, _Instruments] = {}
    for name, row in table.items():
        histogram = meter.create_histogram(f"{PREFIX}{name}.{row.histogram}", unit="ms") if row.histogram else None
        sums = {field: meter.create_counter(f"{PREFIX}{name}.{field}") for field in row.sums}
        made[name] = _Instruments(row, meter.create_counter(f"{PREFIX}{name}"), histogram, sums)
    return made


def setup_metrics(
    mode: str, table: Mapping[str, MetricRow], stream: IO[str] | None = None, endpoint: str = ""
) -> MeterProvider | None:
    stop_metrics()
    config = ObserveConfig.from_mapping({"metrics_mode": mode, "otlp_endpoint": endpoint})
    if not config.metrics_mode:
        return None
    exporter: MetricExporter = (
        OTLPMetricExporter(endpoint=config.otlp_endpoint + METRICS_PATH)
        if config.metrics_mode == OTLP
        else ConsoleMetricExporter(out=stream or sys.stderr)
    )
    reader = PeriodicExportingMetricReader(exporter, export_interval_millis=EXPORT_EVERY_MS)
    provider = MeterProvider(metric_readers=[reader], resource=Resource.create({"service.name": SERVICE}))
    _active.append(_Meters(provider, _instruments(provider, table)))
    return provider


def stop_metrics() -> None:
    while _active:
        _active.pop().provider.shutdown()


def record(name: str, fields: Mapping[str, Value]) -> None:
    if not _active or name not in _active[-1].instruments:
        return
    made = _active[-1].instruments[name]
    labels = {key: fields[key] for key in made.row.labels if fields.get(key) is not None}
    made.counter.add(1, labels)
    value = fields.get(made.row.histogram or "")
    if made.histogram is not None and isinstance(value, int | float) and not isinstance(value, bool):
        made.histogram.record(value, labels)
    for field, counter in made.sums.items():
        amount = fields.get(field)
        if isinstance(amount, int) and not isinstance(amount, bool) and amount > 0:
            counter.add(amount, labels)
