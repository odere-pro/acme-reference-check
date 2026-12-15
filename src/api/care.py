from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from kernel import Code, CodedError

CARE_PATH = Path(__file__).with_name("care.yaml")
PATIENT_PREFIX = "Patient/"


class NoCareRelationship(CodedError):
    code = Code.NO_CARE_RELATIONSHIP


class BadCareTable(CodedError):
    code = Code.BAD_CONFIG


@dataclass(frozen=True)
class CareTable:
    claim: str
    relationships: Mapping[str, frozenset[str]] = field(repr=False)

    def allows(self, claims: Mapping[str, Any], patient_ref: str) -> bool:
        clinician = claims.get(self.claim)
        if not isinstance(clinician, str):
            return False
        patient = patient_ref.removeprefix(PATIENT_PREFIX)
        return patient in self.relationships.get(clinician, frozenset())

    def require(self, claims: Mapping[str, Any], patient_ref: str) -> None:
        if not self.allows(claims, patient_ref):
            raise NoCareRelationship


def _ids(value: Any) -> frozenset[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise BadCareTable
    return frozenset(value)


def load_care(path: Path = CARE_PATH) -> CareTable:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        raise BadCareTable from None
    if not isinstance(raw, dict) or not isinstance(raw.get("claim"), str) or not raw["claim"].strip():
        raise BadCareTable
    table = raw.get("relationships")
    if not isinstance(table, dict) or not all(isinstance(key, str) for key in table):
        raise BadCareTable
    return CareTable(raw["claim"], {key: _ids(value) for key, value in table.items()})
