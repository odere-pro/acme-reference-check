from __future__ import annotations

TIME_OUT = "time_out"
CALL_FAILED = "model_error"
BAD_CONFIG = "bad_config"
CIRCUIT_OPEN = "circuit_open"

CODES = frozenset({TIME_OUT, CALL_FAILED, BAD_CONFIG, CIRCUIT_OPEN})
