from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from kernel import AUDIT_FAULTS, CODE_FAULTS, INPUT_FAULTS, MODEL_FAULTS, START_FAULTS, CheckState, Code

EXIT_BAD_CONFIG = 2
EXIT_AUDIT_KEY_MISSING = 3

HTTP_STATUS: Mapping[Code | CheckState, int] = MappingProxyType(
    {
        **dict.fromkeys(CheckState, 200),
        Code.OK: 200,
        **dict.fromkeys(INPUT_FAULTS, 422),
        Code.UNSUPPORTED_MEDIA_TYPE: 415,
        Code.BODY_TOO_LARGE: 413,
        Code.HTTP_ERROR: 400,
        Code.NOT_FOUND: 404,
        Code.METHOD_NOT_ALLOWED: 405,
        Code.UNAUTHORIZED: 401,
        Code.NO_CARE_RELATIONSHIP: 403,
        Code.RATE_LIMITED: 429,
        Code.MODEL_NOT_READY: 503,
        **dict.fromkeys(AUDIT_FAULTS, 503),
        **dict.fromkeys(START_FAULTS | MODEL_FAULTS | CODE_FAULTS, 500),
    }
)
START_EXIT: Mapping[Code, int] = MappingProxyType(
    {**dict.fromkeys(START_FAULTS, EXIT_BAD_CONFIG), Code.AUDIT_KEY_MISSING: EXIT_AUDIT_KEY_MISSING}
)
