from __future__ import annotations

TIME_OUT = "time_out"
CALL_FAILED = "model_error"
BAD_CONFIG = "bad_config"

CODES = frozenset({TIME_OUT, CALL_FAILED, BAD_CONFIG})
