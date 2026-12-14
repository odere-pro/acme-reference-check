from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from observe.errors import BadLogLevel, BadMetricsMode, BadTraceMode

DEFAULT_LEVEL = "INFO"
LEVEL_NAMES = frozenset({"DEBUG", "INFO", "WARNING", "ERROR"})
CONSOLE = "console"
TRACE_MODES = frozenset({"", CONSOLE})
METRICS_MODES = frozenset({"", CONSOLE})


def _text(mapping: Mapping[str, object], key: str, error: type[Exception]) -> str:
    value = mapping.get(key, "")
    if not isinstance(value, str):
        raise error
    return value.strip()


@dataclass(frozen=True)
class ObserveConfig:
    log_level: str = DEFAULT_LEVEL
    trace_mode: str = ""
    metrics_mode: str = ""

    def __post_init__(self) -> None:
        if self.log_level not in LEVEL_NAMES:
            raise BadLogLevel
        if self.trace_mode not in TRACE_MODES:
            raise BadTraceMode
        if self.metrics_mode not in METRICS_MODES:
            raise BadMetricsMode

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> ObserveConfig:
        level = _text(mapping, "log_level", BadLogLevel).upper() or DEFAULT_LEVEL
        mode = _text(mapping, "trace_mode", BadTraceMode).lower()
        metrics = _text(mapping, "metrics_mode", BadMetricsMode).lower()
        return cls(log_level=level, trace_mode=mode, metrics_mode=metrics)
