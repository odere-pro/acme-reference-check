from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from privacy import Identity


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
