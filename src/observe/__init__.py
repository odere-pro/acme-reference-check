"""The app log and the traces. They hold names, IDs, codes, counts and times, never referral or record text."""

from observe.log import BadLogLevel, LogFieldError, event, logger, setup_logging
from observe.trace import BadTraceMode, setup_tracing

__all__ = [
    "BadLogLevel",
    "BadTraceMode",
    "LogFieldError",
    "event",
    "logger",
    "setup_logging",
    "setup_tracing",
]
