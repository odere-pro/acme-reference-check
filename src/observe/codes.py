from __future__ import annotations

BAD_LOG_LEVEL = "bad_log_level"
BAD_TRACE_MODE = "bad_trace_mode"
BAD_METRICS_MODE = "bad_metrics_mode"
LOG_BAD_FIELD = "log_bad_field"

CODES = frozenset({BAD_LOG_LEVEL, BAD_TRACE_MODE, BAD_METRICS_MODE, LOG_BAD_FIELD})
