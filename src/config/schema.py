"""A schema is closed. An unknown field fails."""

from __future__ import annotations

from typing import Annotated, Any, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator


class _Closed(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Defaults(_Closed):
    temperature: float
    timeout_s: float = Field(gt=0)
    retries: int = Field(ge=0)


class Route(_Closed):
    kind: Literal["ollama", "openrouter", "openai_compatible"]
    base_url: str
    key_env: str | None = None
    provider: dict[str, Any] | None = None

    @property
    def host(self) -> str:
        return urlsplit(self.base_url).hostname or ""


class Heritage(_Closed):
    open_weights: bool
    maker: str
    jurisdiction: str
    licence: str
    card: str
    data_retention: str
    training_data: str | None = None


class Price(_Closed):
    input_usd_per_mtok: float = Field(ge=0)
    output_usd_per_mtok: float = Field(ge=0)
    source: str


class ModelEntry(_Closed):
    route: str
    id: str
    settings: dict[str, Any] = Field(default_factory=dict)
    provider: dict[str, Any] | None = None
    heritage: Heritage
    price: Price | None = None


class Chain(_Closed):
    models: list[str] = Field(min_length=1)
    switch_after_s: list[Annotated[float, Field(gt=0)]] = Field(default_factory=list)

    @model_validator(mode="after")
    def _one_switch_time_per_step_but_the_last(self) -> Chain:
        if len(self.switch_after_s) >= len(self.models):
            raise ValueError("too many switch times")
        return self


class Role(_Closed):
    owner: str
    primary: str
    candidates: list[str] = Field(default_factory=list)
    chains: dict[str, Chain] = Field(default_factory=dict)

    def model_names(self) -> list[str]:
        return [self.primary, *self.candidates, *(m for chain in self.chains.values() for m in chain.models)]


Name = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:@/+-]{0,99}$")]


class ModelsFile(_Closed):
    """A route name and a model name go into the audit line and the log, so each one is a plain token."""

    schema_: Literal["models"] = Field(alias="schema")
    version: int
    defaults: Defaults
    routes: dict[Name, Route] = Field(min_length=1)
    models: dict[Name, ModelEntry] = Field(min_length=1)
    roles: dict[str, Role] = Field(min_length=1)


class ChecklistElement(_Closed):
    element: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    required: bool
    record: Literal["none", "medication", "lab"]
    absent_ok: bool
    max_lab_age_days: int | None = Field(default=None, gt=0)
    codes: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _lab_has_a_maximum_age(self) -> ChecklistElement:
        if self.record == "lab" and self.max_lab_age_days is None:
            raise ValueError("lab element needs max_lab_age_days")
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
