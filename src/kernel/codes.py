from __future__ import annotations

from enum import StrEnum


class Code(StrEnum):
    OK = "ok"
    INTERNAL_ERROR = "error"
    PII_REFUSED = "pii_refused"
    HOST_REFUSED = "host_refused"
    TIME_OUT = "time_out"
    MODEL_ERROR = "model_error"
    BAD_SCHEMA = "bad_schema"
    GATEWAY_ERROR = "gateway_error"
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
    BAD_LOG_LEVEL = "bad_log_level"
    BAD_TRACE_MODE = "bad_trace_mode"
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


class CodedError(Exception):
    code: Code = Code.INTERNAL_ERROR

    def __init__(self, code: Code | None = None) -> None:
        if code is not None:
            self.code = code
        super().__init__(self.code.value)
