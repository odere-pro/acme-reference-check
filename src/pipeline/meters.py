from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from kernel import Code
from observe import MetricRow

METRICS_TABLE: Mapping[str, MetricRow] = MappingProxyType(
    {
        "app_start": MetricRow(labels=("provider", "model", "fallback")),
        "model_call": MetricRow(labels=("model", "route", "outcome"), histogram="ms", sums=("in_tokens", "out_tokens")),
        "model_retry": MetricRow(labels=("model", "reason"), histogram="wait_ms"),
        "model_fallback": MetricRow(labels=("from_model", "to_model", "reason")),
        "warm_up": MetricRow(labels=("model", "outcome")),
        "feedback": MetricRow(labels=("action", "result")),
        "check_error": MetricRow(labels=("error_type",)),
        "model_code_fault": MetricRow(labels=("error_type",)),
        "breaker_open": MetricRow(labels=("model",)),
        "breaker_closed": MetricRow(labels=("model",)),
        "check_done": MetricRow(
            labels=("result", "model", "route", "rules", "prompt", "degraded"),
            histogram="latency_ms",
            sums=("n_findings",),
        ),
        Code.AUDIT_WRITE_FAILED.value: MetricRow(labels=("result",)),
        Code.UNAUTHORIZED.value: MetricRow(labels=("reason",)),
        Code.RATE_LIMITED.value: MetricRow(labels=()),
    }
)
