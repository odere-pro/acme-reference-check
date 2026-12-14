from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError

from gateway import Gateway, GatewayError
from kernel import SYSTEM_CLOCK, Clock
from privacy import Identity

PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "extract@v1.md"
PROMPT_VERSION = "extract@v1"
RETRIES = 2
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n\n", re.DOTALL)
BAD_SCHEMA = "bad_schema"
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


class ExtractFailed(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Extraction:
    items: dict[str, Item]
    model: str
    route: str
    prompt: str
    fenced: str


def fence(masked: str) -> str:
    return f"<untrusted_referral>\n{masked}\n</untrusted_referral>"


def load_prompt(path: Path = PROMPT_PATH) -> str:
    return FRONTMATTER.sub("", path.read_text(encoding="utf-8"), count=1)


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
    gateway: Gateway,
    model: str,
    names: list[str],
    masked: str,
    identity: Identity | None = None,
    template: str | None = None,
    time_limit_s: float | None = None,
    clock: Clock = SYSTEM_CLOCK,
) -> Extraction:
    """A bad schema gets 2 retries on the same model, inside the one time limit."""
    fenced = fence(masked)
    elements = ", ".join(f"`{name}`" for name in names)
    prompt = (template or load_prompt()).replace("{elements}", elements).replace("{text}", fenced)
    limit = gateway.time_limit_s if time_limit_s is None else min(time_limit_s, gateway.time_limit_s)
    deadline = clock.monotonic() + limit
    for _attempt in range(RETRIES + 1):
        try:
            reply = gateway.call(model, prompt, identity, time_limit_s=deadline - clock.monotonic())
        except GatewayError as error:
            raise ExtractFailed(error.code) from None
        try:
            answer = parse(reply.text)
        except ValueError:
            continue
        return Extraction(_keep(answer, names), reply.model, reply.route, PROMPT_VERSION, fenced)
    raise ExtractFailed(BAD_SCHEMA)
