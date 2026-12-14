"""The API reads only one FHIR R4 Bundle in JSON. Other formats, such as HL7 v2, are refused."""

from __future__ import annotations

import json
from typing import Any

from bundle import BAD_BUNDLE, BadBundle, Referral, read_bundle
from kernel import Code, CodedError

MAX_BODY_BYTES = 1_048_576
MEDIA_TYPES = frozenset({"application/fhir+json", "application/json"})
UNSUPPORTED_MEDIA_TYPE = Code.UNSUPPORTED_MEDIA_TYPE
BODY_TOO_LARGE = Code.BODY_TOO_LARGE
NOT_JSON = Code.NOT_JSON
NOT_FHIR_BUNDLE = Code.NOT_FHIR_BUNDLE
NOT_ONE_SERVICE_REQUEST = Code.NOT_ONE_SERVICE_REQUEST
NOT_ONE_PATIENT = Code.NOT_ONE_PATIENT
NO_AUTHORED_ON = Code.NO_AUTHORED_ON


class Refused(CodedError):
    def __init__(self, status: int, code: Code, reason: Code | None = None) -> None:
        super().__init__(code)
        self.status = status
        self.reason = reason

    def body(self) -> dict[str, str]:
        return {"error_code": self.code} if self.reason is None else {"error_code": self.code, "reason": self.reason}


def check_media_type(content_type: str) -> None:
    if content_type.split(";")[0].strip().lower() not in MEDIA_TYPES:
        raise Refused(415, UNSUPPORTED_MEDIA_TYPE)


def check_length(content_length: str | None) -> None:
    if content_length and content_length.isdigit() and int(content_length) > MAX_BODY_BYTES:
        raise Refused(413, BODY_TOO_LARGE)


def check_size(size: int) -> None:
    if size > MAX_BODY_BYTES:
        raise Refused(413, BODY_TOO_LARGE)


def decode(body: bytes) -> str:
    check_size(len(body))
    try:
        return body.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused(422, BAD_BUNDLE, NOT_JSON) from None


def _resources(parsed: dict[str, Any]) -> list[dict[str, Any]]:
    entries = parsed.get("entry")
    if not isinstance(entries, list):
        return []
    found = [entry.get("resource") for entry in entries if isinstance(entry, dict)]
    return [resource for resource in found if isinstance(resource, dict)]


def _count(resources: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [resource for resource in resources if resource.get("resourceType") == kind]


def reason(raw: str) -> Code | None:
    try:
        parsed = json.loads(raw)
    except ValueError:
        return NOT_JSON
    if not isinstance(parsed, dict) or parsed.get("resourceType") != "Bundle":
        return NOT_FHIR_BUNDLE
    resources = _resources(parsed)
    requests = _count(resources, "ServiceRequest")
    if len(requests) != 1:
        return NOT_ONE_SERVICE_REQUEST
    if len(_count(resources, "Patient")) != 1:
        return NOT_ONE_PATIENT
    return None if requests[0].get("authoredOn") else NO_AUTHORED_ON


def read(raw: str) -> Referral:
    found = reason(raw)
    if found is not None:
        raise Refused(422, BAD_BUNDLE, found)
    try:
        return read_bundle(raw)
    except BadBundle:
        raise Refused(422, BAD_BUNDLE, NOT_FHIR_BUNDLE) from None
