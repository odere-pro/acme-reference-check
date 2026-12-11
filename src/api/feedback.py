from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints, ValidationError

from audit import TOKEN_RE
from kernel import Code, CodedError
from observe import event

if TYPE_CHECKING:
    from api.ports import FeedbackSink

FEEDBACK_PATH = Path("out/feedback.jsonl")
STAMP = "%Y-%m-%dT%H:%M:%SZ"
Token = Annotated[str, StringConstraints(pattern=f"^(?:{TOKEN_RE.pattern})$")]
Action = Literal["dismiss", "send_anyway", "accept"]


class FeedbackWriteFailed(CodedError):
    code = Code.FEEDBACK_WRITE_FAILED


class FeedbackIn(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    request_id: Token
    element: Token
    action: Action


class FeedbackEvent(FeedbackIn):
    ts: Token
    user: Token


@dataclass(frozen=True)
class FeedbackLine:
    ts: str
    request_id: str
    user: str
    element: str
    action: str

    def __post_init__(self) -> None:
        try:
            FeedbackEvent.model_validate(asdict(self))
        except ValidationError:
            raise ValueError(Code.BAD_REQUEST.value) from None

    @classmethod
    def build(cls, *, ts: datetime, **fields: str) -> FeedbackLine:
        return cls(ts=ts.astimezone(UTC).strftime(STAMP), **fields)

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=True, separators=(",", ":"))


@dataclass(frozen=True)
class FileFeedbackSink:
    path: Path = FEEDBACK_PATH

    def write(self, line: FeedbackLine) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(line.to_json() + "\n")
        except OSError:
            raise FeedbackWriteFailed from None


def record_feedback(body: FeedbackIn, names: frozenset[str], user: str, now: datetime, sink: FeedbackSink) -> Code:
    if body.element not in names:
        return Code.BAD_REQUEST
    line = FeedbackLine.build(ts=now, user=user, **body.model_dump())
    try:
        sink.write(line)
    except FeedbackWriteFailed as error:
        result = error.code
    else:
        result = Code.OK
    event("feedback", action=body.action, result=result)
    return result
