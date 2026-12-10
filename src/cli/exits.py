from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from kernel import AUDIT_FAULTS, CODE_FAULTS, HTTP_FAULTS, INPUT_FAULTS, MODEL_FAULTS, START_FAULTS, CheckState, Code

EXIT_OK = 0
EXIT_INTERNAL = 1
EXIT_BAD_INPUT = 2
EXIT_AUDIT_KEY_MISSING = 3
EXIT_AUDIT_WRITE_FAILED = 4

EXIT_CODES: Mapping[Code | CheckState, int] = MappingProxyType(
    {
        **dict.fromkeys(CheckState, EXIT_OK),
        Code.OK: EXIT_OK,
        **dict.fromkeys(START_FAULTS | INPUT_FAULTS, EXIT_BAD_INPUT),
        Code.AUDIT_KEY_MISSING: EXIT_AUDIT_KEY_MISSING,
        **dict.fromkeys(AUDIT_FAULTS, EXIT_AUDIT_WRITE_FAILED),
        **dict.fromkeys(MODEL_FAULTS | HTTP_FAULTS | CODE_FAULTS, EXIT_INTERNAL),
    }
)
