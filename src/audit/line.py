from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from kernel import MODEL_FAULTS, SETUP_FAULTS, Code, CodedError

DEFAULT_PATH = Path("out/audit.jsonl")
DEFAULT_DIR = Path("out")
DAILY_NAME = "audit-{day}.jsonl"
DAY_CHARS = 10
MIN_KEY_CHARS = 16
FILE_MODE = 0o600
APPEND_FLAGS = os.O_WRONLY | os.O_APPEND | os.O_CREAT
TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/+-]{0,99}")
HEX64_RE = re.compile(r"[0-9a-f]{64}")
TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")


class AuditKeyMissing(CodedError):
    code = Code.AUDIT_KEY_MISSING


class AuditWriteFailed(CodedError):
    code = Code.AUDIT_WRITE_FAILED


class AuditFieldError(CodedError):
    code = Code.AUDIT_BAD_FIELD

    def __init__(self, field: str) -> None:
        super().__init__()
        self.field = field


@dataclass(frozen=True)
class AuditKey:
    secret: bytes = field(repr=False)
    key_id: str


def audit_key(value: str, key_id: str) -> AuditKey:
    value, key_id = value.strip(), key_id.strip()
    if len(value) < MIN_KEY_CHARS or not TOKEN_RE.fullmatch(key_id):
        raise AuditKeyMissing
    return AuditKey(value.encode("utf-8"), key_id)


def patient_ref_hash(key: bytes, patient_ref: str) -> str:
    return hmac.new(key, patient_ref.encode("utf-8"), hashlib.sha256).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _stamp(moment: datetime) -> str:
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _whole(pattern: re.Pattern[str]) -> str:
    return f"^(?:{pattern.pattern})$"


Token = Annotated[str, StringConstraints(pattern=_whole(TOKEN_RE))]
Hex64 = Annotated[str, StringConstraints(pattern=_whole(HEX64_RE))]
Stamp = Annotated[str, StringConstraints(pattern=_whole(TS_RE))]
Count = Annotated[int, Field(ge=0)]


AUDIT_RESULTS = (
    frozenset(
        {
            Code.OK,
            Code.INTERNAL_ERROR,
            Code.BAD_BUNDLE,
            Code.UNSUPPORTED_MEDIA_TYPE,
            Code.BODY_TOO_LARGE,
            Code.NO_CARE_RELATIONSHIP,
        }
    )
    | MODEL_FAULTS
    | SETUP_FAULTS
    | frozenset({Code.BAD_CHECKLIST, Code.BAD_CONFIG, Code.MODEL_MISSING, Code.MODEL_NOT_EVALUATED})
)


def _audit_result(value: str) -> str:
    if value not in AUDIT_RESULTS:
        raise ValueError(Code.AUDIT_BAD_FIELD)
    return value


class AuditEvent(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    ts: Stamp
    request_id: Token
    user: Token
    patient_ref: Hex64
    key_id: Token
    rules: Token
    prompt: Token
    model: Token
    route: Token
    degraded: bool
    n_findings: Count
    latency_ms: Count
    in_hash: Hex64
    out_hash: Hex64
    result: Annotated[str, AfterValidator(_audit_result)]


@dataclass(frozen=True)
class AuditLine:
    ts: str
    request_id: str
    user: str
    patient_ref: str
    key_id: str
    rules: str
    prompt: str
    model: str
    route: str
    degraded: bool
    n_findings: int
    latency_ms: int
    in_hash: str
    out_hash: str
    result: str

    def __post_init__(self) -> None:
        try:
            AuditEvent.model_validate(asdict(self))
        except ValidationError as exc:
            raise AuditFieldError(str(exc.errors()[0]["loc"][0])) from None

    @classmethod
    def build(cls, *, ts: datetime, **fields: Any) -> AuditLine:
        return cls(ts=_stamp(ts), **fields)

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=True, separators=(",", ":"))


AUDIT_FIELDS = tuple(AuditLine.__dataclass_fields__)


def write_line(line: AuditLine, path: Path = DEFAULT_PATH) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with os.fdopen(os.open(path, APPEND_FLAGS, FILE_MODE), "a", encoding="utf-8") as handle:
            handle.write(line.to_json() + "\n")
    except OSError:
        raise AuditWriteFailed from None


@dataclass(frozen=True)
class FileAuditSink:
    path: Path = DEFAULT_PATH

    def write(self, line: AuditLine) -> None:
        write_line(line, self.path)


def daily_path(folder: Path, ts: str) -> Path:
    return folder / DAILY_NAME.format(day=ts[:DAY_CHARS])


@dataclass(frozen=True)
class DailyAuditSink:
    folder: Path = DEFAULT_DIR

    def write(self, line: AuditLine) -> None:
        write_line(line, daily_path(self.folder, line.ts))


def audit_sink(path: Path | None) -> FileAuditSink | DailyAuditSink:
    return FileAuditSink(path) if path else DailyAuditSink()
