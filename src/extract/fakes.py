from __future__ import annotations

from dataclasses import dataclass, field

from extract.ports import ModelReply
from kernel import Code, CodedError
from privacy import Identity, MaskedText, find_pii

EMPTY_ANSWER = '{"items": []}'


@dataclass(frozen=True)
class FakeReply:
    text: str
    model: str
    route: str


@dataclass
class FakeDoor:
    answer: str = EMPTY_ANSWER
    route: str = "local"
    calls: list[str] = field(default_factory=list)

    def call(
        self, model: str, text: MaskedText, identity: Identity | None = None, time_limit_s: float | None = None
    ) -> ModelReply:
        if find_pii(text, identity):
            raise CodedError(Code.PII_REFUSED)
        self.calls.append(text)
        return FakeReply(self.answer, model, self.route)
