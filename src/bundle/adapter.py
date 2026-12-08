"""Read a FHIR R4 bundle into one `Referral`. A bad bundle gives the code `bad_bundle` and no file text."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from fhir.resources.R4B.bundle import Bundle
from pydantic import ValidationError

from privacy import Identity

BAD_BUNDLE = "bad_bundle"


class BadBundle(Exception):
    code = BAD_BUNDLE

    def __init__(self) -> None:
        super().__init__(self.code)


@dataclass(frozen=True)
class Medication:
    text: str
    status: str


@dataclass(frozen=True)
class Lab:
    code: str
    effective: date


@dataclass(frozen=True)
class Referral:
    request_id: str
    patient_ref: str
    authored_on: date
    text: str
    identity: Identity
    medications: tuple[Medication, ...]
    labs: tuple[Lab, ...]


def _texts(values: Any) -> list[str]:
    return [str(v) for v in values or [] if v]


def _identity(patient: Any) -> Identity:
    names: list[str] = []
    for name in patient.name or []:
        parts = [*_texts(name.given), *_texts([name.family])]
        names += [*parts, " ".join(parts)] if len(parts) > 1 else parts
    addresses = [value for a in patient.address or [] for value in [*_texts(a.line), *_texts([a.postalCode, a.city])]]
    return Identity(
        names=tuple(names),
        pnrs=tuple(_texts(i.value for i in patient.identifier or [])),
        phones=tuple(_texts(t.value for t in patient.telecom or [] if t.system == "phone")),
        addresses=tuple(addresses),
    )


def _medication(resource: Any) -> Medication:
    concept = resource.medicationCodeableConcept
    return Medication(text=str(concept.text or "") if concept else "", status=str(resource.status))


def _labs(resource: Any) -> list[Lab]:
    when = resource.effectiveDateTime
    if when is None:
        return []
    day = when.date() if hasattr(when, "date") and callable(when.date) else when
    return [Lab(code=str(c.code), effective=day) for c in (resource.code.coding or []) if c.code]


def _by_type(bundle: Bundle) -> dict[str, list[Any]]:
    found: dict[str, list[Any]] = {}
    for entry in bundle.entry or []:
        if entry.resource is not None:
            found.setdefault(entry.resource.get_resource_type(), []).append(entry.resource)
    return found


def read_bundle(raw: str) -> Referral:
    """Parse the bundle JSON. It needs exactly one ServiceRequest and one Patient."""
    try:
        found = _by_type(Bundle.model_validate_json(raw))
    except (ValidationError, ValueError):
        raise BadBundle from None
    requests, patients = found.get("ServiceRequest", []), found.get("Patient", [])
    if len(requests) != 1 or len(patients) != 1 or requests[0].authoredOn is None:
        raise BadBundle
    request, patient = requests[0], patients[0]
    return Referral(
        request_id=str(request.id),
        patient_ref=f"Patient/{patient.id}",
        authored_on=request.authoredOn,
        text=" ".join(_texts(n.text for n in request.note or [])),
        identity=_identity(patient),
        medications=tuple(_medication(m) for m in found.get("MedicationStatement", [])),
        labs=tuple(lab for o in found.get("Observation", []) for lab in _labs(o)),
    )


def load_bundle(path: Path) -> Referral:
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise BadBundle from None
    return read_bundle(raw)
