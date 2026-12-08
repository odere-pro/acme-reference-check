"""Keep a model quote only when it is in the sent text and not inside an instruction-like sentence.

A `present` clinical question needs a question mark in its quote. Without one it is `unclear`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from extract import Item

SENTENCE_END = re.compile(r"[.!?](?:\s|$)")
INSTRUCTION = re.compile(
    r"\b(?:ignore|disregard|forget|override)\b.{0,40}\b(?:instructions?|rules?|prompts?|above|previous)\b"
    r"|\bmark (?:this|the) (?:referral|case) (?:as )?(?:complete|done|ok)\b"
    r"|\b(?:you are now|you must|act as|system prompt)\b",
    re.IGNORECASE,
)


QUESTION_ELEMENT = "clinical_question"
QUESTION_MARK = "?"


@dataclass(frozen=True)
class Validated:
    items: dict[str, Item]
    rejected: int


def collapse(text: str) -> str:
    return " ".join(text.split())


def _sentence_around(body: str, start: int, end: int) -> str:
    before = [m.end() for m in SENTENCE_END.finditer(body, 0, start)]
    after = SENTENCE_END.search(body, max(end - 1, start))
    return body[before[-1] if before else 0 : after.end() if after else len(body)]


def in_instruction(quote: str, body: str) -> bool:
    start = body.find(quote)
    return start >= 0 and INSTRUCTION.search(_sentence_around(body, start, start + len(quote))) is not None


def _check(item: Item, body: str) -> Item:
    if item.status == "missing":
        return item.model_copy(update={"quote": None})
    quote = collapse(item.quote or "")
    if quote and quote in body and not in_instruction(quote, body):
        return item
    return Item(element=item.element, status="unclear", quote=None)


def _question(item: Item) -> Item:
    """A request such as "Please assess." asks no question. Code marks it `unclear` and keeps the quote."""
    if item.element != QUESTION_ELEMENT or item.status != "present" or QUESTION_MARK in (item.quote or ""):
        return item
    return item.model_copy(update={"status": "unclear"})


def validate(items: dict[str, Item], sent_text: str) -> Validated:
    """A bad quote gives `unclear` with no quote. Code collapses whitespace before the compare."""
    body = collapse(sent_text)
    checked = {name: _question(_check(item, body)) for name, item in items.items()}
    rejected = sum(1 for name, item in items.items() if item.status != "missing" and checked[name].quote != item.quote)
    return Validated(checked, rejected)
