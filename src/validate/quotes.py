from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from extract import Item
from validate.checker_talk import addresses_checker_only, speaks_to_checker

SENTENCE_END = re.compile(r"[.!?](?:\s|$)")
ABBREVIATIONS = frozenset(
    {
        "i.e.",
        "e.g.",
        "etc.",
        "vs.",
        "cf.",
        "approx.",
        "dr.",
        "nr.",
        "no.",
        "t.ex.",
        "bl.a.",
        "dvs.",
        "d.v.s.",
        "ca.",
        "z.b.",
        "u.a.",
        "bzw.",
        "ggf.",
        "resp.",
        "jfr.",
        "s.k.",
        "o.d.",
    }
)


QUESTION_ELEMENT = "clinical_question"
QUESTION_MARK = "?"


@dataclass(frozen=True)
class Validated:
    items: dict[str, Item]
    rejected: int


def collapse(text: str) -> str:
    return " ".join(text.split())


def _real_end(body: str, match: re.Match[str]) -> bool:
    word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip("([\"'").casefold()
    return word not in ABBREVIATIONS and not body[match.end() : match.end() + 1].islower()


def sentences(body: str) -> list[tuple[int, int]]:
    cuts = [match.end() for match in SENTENCE_END.finditer(body) if _real_end(body, match)]
    return [(start, end) for start, end in zip([0, *cuts], [*cuts, len(body)], strict=True) if start < end]


def _tainted(body: str, spans: list[tuple[int, int]], start: int, end: int) -> bool:
    first = next(index for index, span in enumerate(spans) if span[1] > start)
    last = next(index for index, span in enumerate(spans) if span[1] >= end)
    header = first > 0 and addresses_checker_only(body[slice(*spans[first - 1])])
    return header or speaks_to_checker(body[spans[first][0] : spans[last][1]])


def in_instruction(quote: str, body: str) -> bool:
    starts = [match.start() for match in re.finditer(f"(?={re.escape(quote)})", body)] if quote else []
    spans = sentences(body)
    return any(_tainted(body, spans, start, start + len(quote)) for start in starts)


def names_element(quote: str, terms: Sequence[str]) -> bool:
    folded = quote.casefold()
    return not terms or any(collapse(term).casefold() in folded for term in terms)


def _check(item: Item, body: str, terms: Sequence[str]) -> Item:
    if item.status == "missing":
        return item.model_copy(update={"quote": None})
    quote = collapse(item.quote or "")
    if not (quote and quote in body and names_element(quote, terms)):
        return Item(element=item.element, status="unclear", quote=None)
    if in_instruction(quote, body):
        return Item(element=item.element, status="missing", quote=None)
    return item


def _question(item: Item) -> Item:
    if item.element != QUESTION_ELEMENT or item.status != "present" or QUESTION_MARK in (item.quote or ""):
        return item
    return item.model_copy(update={"status": "unclear"})


def validate(items: dict[str, Item], sent_text: str, *, terms: Mapping[str, Sequence[str]]) -> Validated:
    body = collapse(sent_text)
    checked = {name: _question(_check(item, body, terms.get(name, ()))) for name, item in items.items()}
    rejected = sum(1 for name, item in items.items() if item.status != "missing" and checked[name].quote != item.quote)
    return Validated(checked, rejected)
