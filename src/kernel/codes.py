from __future__ import annotations

from enum import StrEnum


class Code(StrEnum):
    OK = "ok"
    INTERNAL_ERROR = "error"
    PII_REFUSED = "pii_refused"
    HOST_REFUSED = "host_refused"
    TIME_OUT = "time_out"
    MODEL_ERROR = "model_error"
    MODEL_AUTH_ERROR = "model_auth_error"
    MODEL_NOT_FOUND = "model_not_found"
    BAD_SCHEMA = "bad_schema"
    CIRCUIT_OPEN = "circuit_open"
    MODEL_OFF = "model_off"
    MODEL_BUSY = "model_busy"
    TEXT_TOO_LONG = "text_too_long"
    BAD_BUNDLE = "bad_bundle"
    BAD_CHECKLIST = "bad_checklist"
    BAD_CONFIG = "bad_config"
    KEY_MISSING = "key_missing"
    MODEL_MISSING = "model_missing"
    MODEL_NOT_EVALUATED = "model_not_evaluated"
    AUDIT_KEY_MISSING = "audit_key_missing"
    AUDIT_WRITE_FAILED = "audit_write_failed"
    AUDIT_BAD_FIELD = "audit_bad_field"
    AUDIT_UNAVAILABLE = "audit_unavailable"
    FEEDBACK_WRITE_FAILED = "feedback_write_failed"
    BAD_LOG_LEVEL = "bad_log_level"
    BAD_TRACE_MODE = "bad_trace_mode"
    BAD_METRICS_MODE = "bad_metrics_mode"
    LOG_BAD_FIELD = "log_bad_field"
    REMOTE_ROUTE_REFUSED = "remote_route_refused"
    UNSUPPORTED_MEDIA_TYPE = "unsupported_media_type"
    BODY_TOO_LARGE = "body_too_large"
    NOT_JSON = "not_json"
    NOT_FHIR_BUNDLE = "not_fhir_bundle"
    NOT_ONE_SERVICE_REQUEST = "not_one_service_request"
    NOT_ONE_PATIENT = "not_one_patient"
    NO_AUTHORED_ON = "no_authored_on"
    NOT_FOUND = "not_found"
    METHOD_NOT_ALLOWED = "method_not_allowed"
    HTTP_ERROR = "http_error"
    BAD_REQUEST = "bad_request"
    UNAUTHORIZED = "unauthorized"
    NO_CARE_RELATIONSHIP = "no_care_relationship"
    RATE_LIMITED = "rate_limited"
    MODEL_NOT_READY = "model_not_ready"
    API_AUTH_MISSING = "api_auth_missing"
    BAD_TLS_CONFIG = "bad_tls_config"


class CheckState(StrEnum):
    OK = "ok"
    DEGRADED = "degraded"
    EMPTY_TEXT = "empty_text"
    REFUSED = "refused"


MODEL_FAULTS = frozenset(
    {
        Code.PII_REFUSED,
        Code.HOST_REFUSED,
        Code.TIME_OUT,
        Code.MODEL_ERROR,
        Code.MODEL_AUTH_ERROR,
        Code.MODEL_NOT_FOUND,
        Code.BAD_SCHEMA,
        Code.CIRCUIT_OPEN,
        Code.MODEL_OFF,
        Code.MODEL_BUSY,
        Code.TEXT_TOO_LONG,
    }
)
SETUP_FAULTS = frozenset({Code.KEY_MISSING, Code.MODEL_AUTH_ERROR, Code.MODEL_NOT_FOUND})
START_FAULTS = frozenset(
    {
        Code.BAD_CHECKLIST,
        Code.BAD_CONFIG,
        Code.KEY_MISSING,
        Code.MODEL_MISSING,
        Code.MODEL_NOT_EVALUATED,
        Code.AUDIT_KEY_MISSING,
        Code.BAD_LOG_LEVEL,
        Code.BAD_TRACE_MODE,
        Code.BAD_METRICS_MODE,
        Code.REMOTE_ROUTE_REFUSED,
        Code.API_AUTH_MISSING,
        Code.BAD_TLS_CONFIG,
    }
)
INPUT_FAULTS = frozenset(
    {
        Code.BAD_BUNDLE,
        Code.BAD_REQUEST,
        Code.UNSUPPORTED_MEDIA_TYPE,
        Code.BODY_TOO_LARGE,
        Code.NOT_JSON,
        Code.NOT_FHIR_BUNDLE,
        Code.NOT_ONE_SERVICE_REQUEST,
        Code.NOT_ONE_PATIENT,
        Code.NO_AUTHORED_ON,
    }
)
HTTP_FAULTS = frozenset(
    {
        Code.NOT_FOUND,
        Code.METHOD_NOT_ALLOWED,
        Code.HTTP_ERROR,
        Code.UNAUTHORIZED,
        Code.NO_CARE_RELATIONSHIP,
        Code.RATE_LIMITED,
        Code.MODEL_NOT_READY,
    }
)
AUDIT_FAULTS = frozenset({Code.AUDIT_WRITE_FAILED, Code.AUDIT_UNAVAILABLE, Code.FEEDBACK_WRITE_FAILED})
CODE_FAULTS = frozenset({Code.INTERNAL_ERROR, Code.AUDIT_BAD_FIELD, Code.LOG_BAD_FIELD})
FAULT_GROUPS = (MODEL_FAULTS, START_FAULTS, INPUT_FAULTS, HTTP_FAULTS, AUDIT_FAULTS, CODE_FAULTS)


class CodedError(Exception):
    code: Code = Code.INTERNAL_ERROR

    def __init__(self, code: Code | None = None, reason: Code | None = None) -> None:
        if code is not None:
            self.code = code
        self.reason = reason
        super().__init__(self.code.value)
