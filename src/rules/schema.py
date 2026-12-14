from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Term = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class _Closed(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ChecklistElement(_Closed):
    element: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    required: bool
    record: Literal["none", "medication", "lab"]
    absent_ok: bool
    max_lab_age_days: int | None = Field(default=None, gt=0)
    codes: list[str] = Field(default_factory=list)
    terms: tuple[Term, ...] = ()

    @model_validator(mode="after")
    def _lab_has_a_maximum_age(self) -> ChecklistElement:
        if self.record == "lab" and self.max_lab_age_days is None:
            raise ValueError("lab element needs max_lab_age_days")
        return self

    @model_validator(mode="after")
    def _lab_has_codes(self) -> ChecklistElement:
        if self.record == "lab" and not self.codes:
            raise ValueError("lab element needs codes")
        return self

    @model_validator(mode="after")
    def _terms_are_unique(self) -> ChecklistElement:
        folded = [term.casefold() for term in self.terms]
        if len(set(folded)) != len(folded):
            raise ValueError("duplicate term")
        return self


class Checklist(_Closed):
    schema_: Literal["refcheck-checklist"] = Field(alias="schema")
    version: str
    specialty: str
    elements: list[ChecklistElement] = Field(min_length=1)

    @model_validator(mode="after")
    def _names_are_unique(self) -> Checklist:
        names = self.names()
        if len(set(names)) != len(names):
            raise ValueError("duplicate element")
        return self

    def names(self) -> list[str]:
        return [e.element for e in self.elements]
