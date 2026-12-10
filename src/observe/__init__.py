"""The app log and the traces. They hold names, IDs, codes, counts and times, never referral or record text."""

from observe.log import LEVEL_ENV, BadLogLevel, LogFieldError, event, logger, setup_logging
from observe.trace import TRACE_ENV, BadTraceMode, setup_tracing

__all__ = [
    "LEVEL_ENV",
    "TRACE_ENV",
    "BadLogLevel",
    "BadTraceMode",
    "LogFieldError",
    "event",
    "logger",
    "setup_logging",
    "setup_tracing",
]
