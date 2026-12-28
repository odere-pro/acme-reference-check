from __future__ import annotations

from typing import Any

from fastapi.responses import JSONResponse
from pydantic import BaseModel

from api.status import HTTP_STATUS
from kernel import Code
from pipeline import Output

Answers = dict[int | str, dict[str, Any]]

FHIR_JSON = "application/fhir+json"
ERROR_JSON = "application/json"
ERROR_SCHEMA = {"$ref": "#/components/schemas/ErrorBody"}
GUARDED = (Code.UNAUTHORIZED, Code.RATE_LIMITED, Code.INTERNAL_ERROR)


class StatusBody(BaseModel):
    status: str


class ErrorBody(BaseModel):
    error_code: str
    reason: str | None = None


class FhirResponse(JSONResponse):
    media_type = FHIR_JSON

    def render(self, content: Any) -> bytes:
        return str(content).encode("utf-8")


def _described(codes: tuple[Code, ...]) -> dict[int, str]:
    statuses = sorted({HTTP_STATUS[code] for code in codes})
    return {status: ", ".join(f"`{code}`" for code in codes if HTTP_STATUS[code] == status) for status in statuses}


def _errors(*codes: Code) -> Answers:
    return {status: {"model": ErrorBody, "description": text} for status, text in _described(codes).items()}


def _fhir_errors(*codes: Code) -> Answers:
    content = {ERROR_JSON: {"schema": ERROR_SCHEMA}}
    return {status: {"content": content, "description": text} for status, text in _described(codes).items()}


READY_ANSWERS: Answers = {200: {"model": StatusBody}, **_errors(Code.MODEL_NOT_READY)}
CHECK_ANSWERS: Answers = {
    200: {"model": Output, "description": "The result. It can have `degraded: true`"},
    **_fhir_errors(
        *GUARDED,
        Code.NO_CARE_RELATIONSHIP,
        Code.BODY_TOO_LARGE,
        Code.UNSUPPORTED_MEDIA_TYPE,
        Code.BAD_BUNDLE,
        Code.AUDIT_UNAVAILABLE,
    ),
}
FEEDBACK_ANSWERS: Answers = {
    200: {"model": StatusBody},
    **_errors(*GUARDED, Code.BAD_REQUEST, Code.FEEDBACK_WRITE_FAILED),
}
