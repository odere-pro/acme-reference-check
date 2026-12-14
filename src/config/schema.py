from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Annotated, Any, Literal
from urllib.parse import urlsplit

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StrictFloat,
    StrictInt,
    StringConstraints,
    model_validator,
)


class _Closed(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


Name = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:@/+-]{0,99}$")]
KeyName = Annotated[str, StringConstraints(pattern=r"^[A-Z][A-Z0-9_]*_API_KEY$")]
ReadOnly = Annotated[Mapping[str, Any], AfterValidator(MappingProxyType)]
Term = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Route(_Closed):
    kind: Literal["ollama", "openrouter", "openai_compatible"]
    base_url: str
    key_env: KeyName | None = None
    provider: ReadOnly | None = None
    default_model: Name | None = None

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


class Eval(_Closed):
    result: Literal["pass", "fail", "too_slow", "not_measured"]
    prompt: str
    source: str


class ModelEntry(_Closed):
    route: str
    id: str
    settings: ReadOnly = Field(default_factory=dict)
    provider: ReadOnly | None = None
    heritage: Heritage
    price: Price | None = None
    eval: Eval | None = None


class RetryBlock(_Closed):
    tries: StrictInt
    base_s: StrictFloat | StrictInt
    factor: StrictFloat | StrictInt
    cap_s: StrictFloat | StrictInt
    min_try_s: StrictFloat | StrictInt


class BreakerBlock(_Closed):
    faults: StrictInt
    cool_s: StrictFloat | StrictInt


class ResilienceBlock(_Closed):
    retry: RetryBlock
    breaker: BreakerBlock


class ModelsFile(_Closed):
    schema_: Literal["models"] = Field(alias="schema")
    version: Literal[2]
    routes: dict[Name, Route] = Field(min_length=1)
    models: dict[Name, ModelEntry] = Field(min_length=1)
    resilience: ResilienceBlock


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


@dataclass(frozen=True)
class ModelsConfig:
    routes: Mapping[str, Route]
    models: Mapping[str, ModelEntry]
    resilience: ResilienceBlock

    def __post_init__(self) -> None:
        object.__setattr__(self, "routes", MappingProxyType(dict(self.routes)))
        object.__setattr__(self, "models", MappingProxyType(dict(self.models)))

    def host_of(self, model: str) -> str:
        return self.routes[self.models[model].route].host

    def allowed_hosts(self) -> frozenset[str]:
        return frozenset(route.host for route in self.routes.values())
