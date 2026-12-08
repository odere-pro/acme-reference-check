from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import NewType

PNR_RE = re.compile(r"(?<![\d-])(?:19|20)?\d{6}[-+]?\d{4}(?!\d)")
PHONE_RE = re.compile(
    r"(?<![\w-])(?:\+46\s?|0)\d{1,3}[\s-]?\d{2,3}(?:[\s-]?\d{3}[\s-]?\d{2}|(?:[\s-]?\d{2}){2})(?![\d-])"
)
STREET_RE = re.compile(r"\b[A-ZÅÄÖ][a-zåäö]+(?:gatan|vägen|väg|gränd|torget|backe|allé|stigen|plan)\s+\d+[A-Za-z]?\b")
POSTCODE_RE = re.compile(r"(?<!\d)\d{3}\s\d{2}\s+[A-ZÅÄÖ][a-zåäö]+")
MaskedText = NewType("MaskedText", str)
PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("pnr", PNR_RE),
    ("phone", PHONE_RE),
    ("address", STREET_RE),
    ("address", POSTCODE_RE),
)


@dataclass(frozen=True)
class Identity:
    names: tuple[str, ...] = ()
    pnrs: tuple[str, ...] = ()
    phones: tuple[str, ...] = ()
    addresses: tuple[str, ...] = ()

    def values(self) -> dict[str, str]:
        kinds = (("name", self.names), ("pnr", self.pnrs), ("phone", self.phones), ("address", self.addresses))
        return {_norm(value): kind for kind, values in kinds for value in values if value.strip()}


def _norm(value: str) -> str:
    return " ".join(value.split()).casefold()


@dataclass(frozen=True)
class Masked:
    text: MaskedText
    counts: dict[str, int] = field(default_factory=dict)


class _Placeholders:
    def __init__(self) -> None:
        self.seen: dict[tuple[str, str], str] = {}
        self.counts: dict[str, int] = {}

    def token(self, kind: str, value: str) -> str:
        key = (kind, value)
        if key not in self.seen:
            self.counts[kind] = self.counts.get(kind, 0) + 1
            self.seen[key] = f"[{kind.upper()}-{self.counts[kind]}]"
        return self.seen[key]


def _known_re(values: dict[str, str]) -> re.Pattern[str] | None:
    if not values:
        return None
    words = "|".join(_spaced(v) for v in sorted(values, key=len, reverse=True))
    return re.compile(rf"(?<!\w)(?:{words})(?!\w)", re.IGNORECASE)


def _spaced(value: str) -> str:
    return r"\s+".join(re.escape(part) for part in value.split())


def _known_kind(values: dict[str, str]) -> Callable[[str], str]:
    def kind_of(value: str) -> str:
        return values[_norm(value)]

    return kind_of


def _replace(kind_of: Callable[[str], str], tokens: _Placeholders) -> Callable[[re.Match[str]], str]:
    def sub(match: re.Match[str]) -> str:
        value = match.group(0)
        return tokens.token(kind_of(value), _norm(value))

    return sub


def _fixed(kind: str) -> Callable[[str], str]:
    def kind_of(_value: str) -> str:
        return kind

    return kind_of


def mask(text: str, identity: Identity | None = None) -> Masked:
    tokens = _Placeholders()
    values = (identity or Identity()).values()
    known = _known_re(values)
    if known is not None:
        text = known.sub(_replace(_known_kind(values), tokens), text)
    for kind, pattern in PATTERNS:
        text = pattern.sub(_replace(_fixed(kind), tokens), text)
    return Masked(text=MaskedText(text), counts=dict(tokens.counts))


def insert(template: str, slot: str, masked: MaskedText) -> MaskedText:
    return MaskedText(template.replace(slot, masked))


def find_pii(text: str, identity: Identity | None = None) -> list[str]:
    values = (identity or Identity()).values()
    known = _known_re(values)
    kinds = sorted({values[_norm(m.group(0))] for m in known.finditer(text)}) if known is not None else []
    return kinds + [kind for kind, pattern in PATTERNS if pattern.search(text) and kind not in kinds]


def has_personal_data(text: str, identity: Identity | None = None) -> bool:
    return bool(find_pii(text, identity))
