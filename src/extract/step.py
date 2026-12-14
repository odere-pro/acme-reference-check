from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict, ValidationError

from kernel import Code, CodedError
from privacy import Identity, MaskedText, insert

PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "extract@v1.md"
PROMPT_VERSION = "extract@v1"
BAD_SCHEMA = Code.BAD_SCHEMA
TEXT_SLOT = "{text}"
FENCE = f"<untrusted_referral>\n{TEXT_SLOT}\n</untrusted_referral>"
CODE_FENCE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.DOTALL)

ModelStatus = Literal["present", "stated_absent", "missing", "unclear"]


class Item(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    element: str
    status: ModelStatus
    quote: str | None = None


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    items: list[Item]


class ExtractFailed(CodedError):
    pass


class ModelReply(Protocol):
    @property
    def text(self) -> str: ...

    @property
    def model(self) -> str: ...

    @property
    def route(self) -> str: ...


class ModelDoor(Protocol):
    def call(
        self, model: str, text: MaskedText, identity: Identity | None = None, time_limit_s: float | None = None
    ) -> ModelReply: ...


@dataclass(frozen=True)
class Extraction:
    items: dict[str, Item]
    model: str
    route: str
    prompt: str
    fenced: str


def fence(masked: MaskedText) -> MaskedText:
    return insert(FENCE, TEXT_SLOT, masked)


def parse(text: str) -> Answer:
    match = CODE_FENCE.match(text)
    body = match.group(1) if match else text
    try:
        return Answer.model_validate(json.loads(body))
    except (json.JSONDecodeError, ValidationError):
        raise ValueError(BAD_SCHEMA) from None


def _keep(answer: Answer, names: list[str]) -> dict[str, Item]:
    found: dict[str, Item] = {}
    for item in answer.items:
        if item.element in names and item.element not in found:
            found[item.element] = item
    return {name: found[name] for name in names if name in found}


def extract(
    gateway: ModelDoor,
    model: str,
    names: list[str],
    masked: MaskedText,
    template: str,
    identity: Identity | None = None,
    time_limit_s: float | None = None,
) -> Extraction:
    fenced = fence(masked)
    elements = ", ".join(f"`{name}`" for name in names)
    prompt = insert(template.replace("{elements}", elements), TEXT_SLOT, fenced)
    try:
        reply = gateway.call(model, prompt, identity, time_limit_s=time_limit_s)
    except CodedError as error:
        raise ExtractFailed(error.code) from None
    try:
        answer = parse(reply.text)
    except ValueError:
        raise ExtractFailed(BAD_SCHEMA) from None
    return Extraction(_keep(answer, names), reply.model, reply.route, PROMPT_VERSION, fenced)
