"""Swagger shows synthetic bundles only."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from api.intake import MEDIA_TYPES

EXAMPLES_DIR = Path("data/synthetic")
SHOWN = {
    "bundle-08": "Complete text, but no medicine list",
    "bundle-06": "No clear question for the specialist",
    "bundle-19": "Injection text in the referral",
}
HL7_V2 = "MSH|^~\\&|LAB|ACME|||20261201||ORU^R01|1|P|2.5"


def _load(folder: Path, name: str) -> dict[str, Any] | None:
    path = folder / f"{name}.json"
    if not path.is_file():
        return None
    loaded: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return loaded


def _changed(base: dict[str, Any], kind: str, times: int) -> dict[str, Any]:
    kept = [e for e in base["entry"] if e["resource"]["resourceType"] != kind]
    copies = [e for e in base["entry"] if e["resource"]["resourceType"] == kind] * times
    return {**base, "entry": kept + copies}


def _fhir_examples(folder: Path) -> dict[str, Any]:
    examples: dict[str, Any] = {}
    for name, summary in SHOWN.items():
        value = _load(folder, name)
        if value is not None:
            examples[name] = {"summary": summary, "value": value}
    base = _load(folder, "bundle-08")
    if base is not None:
        examples["no-patient"] = {"summary": "Corrupted: no Patient", "value": _changed(base, "Patient", 0)}
        examples["two-service-requests"] = {
            "summary": "Corrupted: 2 ServiceRequests",
            "value": _changed(base, "ServiceRequest", 2),
        }
    return examples


def request_body(folder: Path = EXAMPLES_DIR) -> dict[str, Any]:
    fhir = {"schema": {"type": "object"}, "examples": _fhir_examples(folder)}
    content = {media: fhir for media in sorted(MEDIA_TYPES)}
    content["text/plain"] = {
        "schema": {"type": "string"},
        "examples": {"hl7-v2": {"summary": "Refused: HL7 v2 text", "value": HL7_V2}},
    }
    return {"requestBody": {"required": True, "content": content}}
