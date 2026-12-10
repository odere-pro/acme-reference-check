from __future__ import annotations

BAD_CONFIG = "bad_config"
UNAUTHORIZED = "unauthorized"
BAD_TLS_CONFIG = "bad_tls_config"
RATE_LIMITED = "rate_limited"

CODES = frozenset({BAD_CONFIG, UNAUTHORIZED, BAD_TLS_CONFIG, RATE_LIMITED})
