from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, fields
from typing import Any

from resilience.errors import BadBreakerPolicy, BadLimitPolicy, BadRetryPolicy

DEFAULT_TRIES = 3
MAX_TRIES = 10
DEFAULT_FAULTS = 3
MAX_FAULTS = 100
DEFAULT_COOL_S = 30.0
DEFAULT_THREADS = 8
MAX_THREADS = 64


def _number(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool) and math.isfinite(value)


@dataclass(frozen=True)
class RetryPolicy:
    tries: int = DEFAULT_TRIES
    base_s: float = 0.0
    factor: float = 1.0
    cap_s: float = 0.0
    min_try_s: float = 0.0

    def __post_init__(self) -> None:
        if isinstance(self.tries, bool) or not isinstance(self.tries, int) or not 1 <= self.tries <= MAX_TRIES:
            raise BadRetryPolicy
        if not all(_number(value) for value in (self.base_s, self.factor, self.cap_s, self.min_try_s)):
            raise BadRetryPolicy
        if self.base_s < 0 or self.factor < 1 or self.cap_s < 0 or self.min_try_s < 0:
            raise BadRetryPolicy

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> RetryPolicy:
        names = {field.name for field in fields(cls)}
        if not set(mapping) <= names:
            raise BadRetryPolicy
        values: dict[str, Any] = {name: mapping[name] for name in names if name in mapping}
        return cls(**values)


@dataclass(frozen=True)
class BreakerPolicy:
    faults: int = DEFAULT_FAULTS
    cool_s: float = DEFAULT_COOL_S

    def __post_init__(self) -> None:
        if isinstance(self.faults, bool) or not isinstance(self.faults, int) or not 1 <= self.faults <= MAX_FAULTS:
            raise BadBreakerPolicy
        if not _number(self.cool_s) or self.cool_s <= 0:
            raise BadBreakerPolicy

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> BreakerPolicy:
        names = {field.name for field in fields(cls)}
        if not set(mapping) <= names:
            raise BadBreakerPolicy
        values: dict[str, Any] = {name: mapping[name] for name in names if name in mapping}
        return cls(**values)


@dataclass(frozen=True)
class LimitPolicy:
    threads: int = DEFAULT_THREADS

    def __post_init__(self) -> None:
        if isinstance(self.threads, bool) or not isinstance(self.threads, int) or not 1 <= self.threads <= MAX_THREADS:
            raise BadLimitPolicy

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> LimitPolicy:
        names = {field.name for field in fields(cls)}
        if not set(mapping) <= names:
            raise BadLimitPolicy
        values: dict[str, Any] = {name: mapping[name] for name in names if name in mapping}
        return cls(**values)


def backoff(policy: RetryPolicy, n: int) -> float:
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("bad_retry_number")
    return min(policy.cap_s, policy.base_s * policy.factor ** (n - 1))
