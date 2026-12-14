from __future__ import annotations

from resilience import codes


class ResilienceError(Exception):
    code: str

    def __init__(self) -> None:
        super().__init__(self.code)


class TimedOut(ResilienceError):
    code = codes.TIME_OUT


class CallFailed(ResilienceError):
    code = codes.CALL_FAILED


class CodeFault(ResilienceError):
    code = codes.CALL_FAILED

    def __init__(self, kind: str) -> None:
        super().__init__()
        self.kind = kind


class BadRetryPolicy(ResilienceError):
    code = codes.BAD_CONFIG


class BadBreakerPolicy(ResilienceError):
    code = codes.BAD_CONFIG


class CircuitOpen(ResilienceError):
    code = codes.CIRCUIT_OPEN


class Busy(ResilienceError):
    code = codes.BUSY


class BadLimitPolicy(ResilienceError):
    code = codes.BAD_CONFIG
