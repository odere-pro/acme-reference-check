from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError

from gateway import Gateway, GatewayError
from privacy import Identity

PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "extract@v1.md"
PROMPT_VERSION = "extract@v1"
ROLE = "extract"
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


def _parses(text: str) -> bool:
    try:
        parse(text)
    except ValueError:
        return False
    return True


def extract(
    gateway: Gateway,
    names: list[str],
    masked: str,
    identity: Identity | None = None,
    template: str | None = None,
    chain: str | None = None,
) -> Extraction:
    """With a chain, a bad schema moves to the next model. Without a chain, the one model gets 2 retries."""
    fenced = fence(masked)
    elements = ", ".join(f"`{name}`" for name in names)
    prompt = (template or load_prompt()).replace("{elements}", elements).replace("{text}", fenced)
    deadline = time.monotonic() + gateway.time_limit_s
    for _attempt in range(RETRIES + 1):
        try:
            reply = gateway.call(
                ROLE,
                prompt,
                identity,
                chain=chain,
                time_limit_s=deadline - time.monotonic(),
                accept=_parses if chain is not None else None,
            )
        except GatewayError as error:
            raise ExtractFailed(error.code) from None
        try:
            answer = parse(reply.text)
        except ValueError:
            continue
        return Extraction(_keep(answer, names), reply.model, reply.route, PROMPT_VERSION, fenced)
    raise ExtractFailed(BAD_SCHEMA)
