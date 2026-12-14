from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from resilience.errors import BadRetryPolicy

DEFAULT_RETRIES = 2


@dataclass(frozen=True)
class RetryPolicy:
    retries: int = DEFAULT_RETRIES

    def __post_init__(self) -> None:
        if isinstance(self.retries, bool) or not isinstance(self.retries, int) or self.retries < 0:
            raise BadRetryPolicy

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> RetryPolicy:
        value = mapping.get("retries", DEFAULT_RETRIES)
        if isinstance(value, bool) or not isinstance(value, int):
            raise BadRetryPolicy
        return cls(retries=value)
