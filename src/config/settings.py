from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

PROVIDER_ENV = "REFGAP_PROVIDER"
MODEL_ENV = "REFGAP_MODEL"
LEVEL_ENV = "REFGAP_LOG_LEVEL"
TRACE_ENV = "REFGAP_TRACE"
METRICS_ENV = "REFGAP_METRICS"
OTLP_ENDPOINT_ENV = "OTEL_EXPORTER_OTLP_ENDPOINT"
AUDIT_KEY_ENV = "AUDIT_HMAC_KEY"
AUDIT_KEY_ID_ENV = "AUDIT_HMAC_KEY_ID"
API_USER_ENV = "REFGAP_API_USER"
API_PASSWORD_ENV = "REFGAP_API_PASSWORD"  # noqa: S105
TLS_CERT_ENV = "REFGAP_TLS_CERT"
TLS_KEY_ENV = "REFGAP_TLS_KEY"
MODEL_OFF_ENV = "REFGAP_MODEL_OFF"
ON_VALUES = frozenset({"1", "true", "on", "yes"})
KEY_SUFFIX = "_API_KEY"


@dataclass(frozen=True)
class Settings:
    provider: str | None = None
    model: str | None = None
    log_level: str = ""
    trace_mode: str = ""
    metrics_mode: str = ""
    otlp_endpoint: str = ""
    audit_key: str = field(default="", repr=False)
    audit_key_id: str = ""
    api_user: str = field(default="", repr=False)
    api_password: str = field(default="", repr=False)
    tls_cert: str = ""
    tls_key: str = ""
    model_off: bool = False
    keys: Mapping[str, str] = field(default_factory=dict, repr=False)

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> Settings:
        return cls(
            provider=env.get(PROVIDER_ENV, "").strip() or None,
            model=env.get(MODEL_ENV, "").strip() or None,
            log_level=env.get(LEVEL_ENV, ""),
            trace_mode=env.get(TRACE_ENV, ""),
            metrics_mode=env.get(METRICS_ENV, ""),
            otlp_endpoint=env.get(OTLP_ENDPOINT_ENV, ""),
            audit_key=env.get(AUDIT_KEY_ENV, ""),
            audit_key_id=env.get(AUDIT_KEY_ID_ENV, ""),
            api_user=env.get(API_USER_ENV, ""),
            api_password=env.get(API_PASSWORD_ENV, ""),
            tls_cert=env.get(TLS_CERT_ENV, ""),
            tls_key=env.get(TLS_KEY_ENV, ""),
            model_off=env.get(MODEL_OFF_ENV, "").strip().lower() in ON_VALUES,
            keys=MappingProxyType({name: value for name, value in env.items() if name.endswith(KEY_SUFFIX)}),
        )
