from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from extract import Item
from validate.checker_talk import speaks_to_checker

SENTENCE_END = re.compile(r"[.!?](?:\s|$)")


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
    starts = [match.start() for match in re.finditer(f"(?={re.escape(quote)})", body)] if quote else []
    return any(speaks_to_checker(_sentence_around(body, start, start + len(quote))) for start in starts)


def names_element(quote: str, terms: Sequence[str]) -> bool:
    folded = quote.casefold()
    return not terms or any(collapse(term).casefold() in folded for term in terms)


def _check(item: Item, body: str, terms: Sequence[str]) -> Item:
    if item.status == "missing":
        return item.model_copy(update={"quote": None})
    quote = collapse(item.quote or "")
    if quote and quote in body and names_element(quote, terms) and not in_instruction(quote, body):
        return item
    return Item(element=item.element, status="unclear", quote=None)


def _question(item: Item) -> Item:
    if item.element != QUESTION_ELEMENT or item.status != "present" or QUESTION_MARK in (item.quote or ""):
        return item
    return item.model_copy(update={"status": "unclear"})


def validate(items: dict[str, Item], sent_text: str, *, terms: Mapping[str, Sequence[str]]) -> Validated:
    body = collapse(sent_text)
    checked = {name: _question(_check(item, body, terms.get(name, ()))) for name, item in items.items()}
    rejected = sum(1 for name, item in items.items() if item.status != "missing" and checked[name].quote != item.quote)
    return Validated(checked, rejected)
