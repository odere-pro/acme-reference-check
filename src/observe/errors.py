from __future__ import annotations

from observe import codes


class ObserveError(Exception):
    code: str

    def __init__(self) -> None:
        super().__init__(self.code)


class BadLogLevel(ObserveError):
    code = codes.BAD_LOG_LEVEL


class BadTraceMode(ObserveError):
    code = codes.BAD_TRACE_MODE


class BadMetricsMode(ObserveError):
    code = codes.BAD_METRICS_MODE


class LogFieldError(ValueError):
    code = codes.LOG_BAD_FIELD

    def __init__(self, field: str) -> None:
        super().__init__(f"{self.code}: {field}")
        self.field = field
