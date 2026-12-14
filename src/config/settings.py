from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

PROVIDER_ENV = "REFGAP_PROVIDER"
MODEL_ENV = "REFGAP_MODEL"
LEVEL_ENV = "REFGAP_LOG_LEVEL"
TRACE_ENV = "REFGAP_TRACE"
METRICS_ENV = "REFGAP_METRICS"
AUDIT_KEY_ENV = "AUDIT_HMAC_KEY"
KEY_SUFFIX = "_API_KEY"


@dataclass(frozen=True)
class Settings:
    provider: str | None = None
    model: str | None = None
    log_level: str = ""
    trace_mode: str = ""
    metrics_mode: str = ""
    audit_key: str = field(default="", repr=False)
    keys: Mapping[str, str] = field(default_factory=dict, repr=False)

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> Settings:
        return cls(
            provider=env.get(PROVIDER_ENV, "").strip() or None,
            model=env.get(MODEL_ENV, "").strip() or None,
            log_level=env.get(LEVEL_ENV, ""),
            trace_mode=env.get(TRACE_ENV, ""),
            metrics_mode=env.get(METRICS_ENV, ""),
            audit_key=env.get(AUDIT_KEY_ENV, ""),
            keys=MappingProxyType({name: value for name, value in env.items() if name.endswith(KEY_SUFFIX)}),
        )
