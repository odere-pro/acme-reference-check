"""One audit line per check. IDs, codes, counts, hashes and times only: no free text."""

from __future__ import annotations

import hashlib
import hmac
import json
import re
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from kernel import Code, CodedError

KEY_ENV = "AUDIT_HMAC_KEY"
EXIT_AUDIT_KEY_MISSING = 3
EXIT_AUDIT_WRITE_FAILED = 4
DEFAULT_PATH = Path("out/audit.jsonl")
TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/+-]{0,99}")
HEX64_RE = re.compile(r"[0-9a-f]{64}")
TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")


class AuditKeyMissing(CodedError):
    code = Code.AUDIT_KEY_MISSING
    exit_code = EXIT_AUDIT_KEY_MISSING


class AuditWriteFailed(CodedError):
    code = Code.AUDIT_WRITE_FAILED
    exit_code = EXIT_AUDIT_WRITE_FAILED


class AuditFieldError(ValueError):
    code = Code.AUDIT_BAD_FIELD

    def __init__(self, field: str) -> None:
        super().__init__(f"{self.code}: {field}")
        self.field = field


def audit_key(env: Mapping[str, str]) -> bytes:
    """The HMAC key from the environment. It has no default value."""
    value = env.get(KEY_ENV, "").strip()
    if not value:
        raise AuditKeyMissing
    return value.encode("utf-8")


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


AUDIT_RESULTS = frozenset(
    {
        Code.OK,
        Code.PII_REFUSED,
        Code.TIME_OUT,
        Code.MODEL_ERROR,
        Code.BAD_SCHEMA,
        Code.HOST_REFUSED,
        Code.BAD_BUNDLE,
        Code.BAD_CHECKLIST,
        Code.BAD_CONFIG,
        Code.KEY_MISSING,
        Code.MODEL_MISSING,
        Code.MODEL_NOT_EVALUATED,
        Code.INTERNAL_ERROR,
    }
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
    """A check whose audit line cannot be written fails closed: the caller gets no result."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(line.to_json() + "\n")
    except OSError:
        raise AuditWriteFailed from None


@dataclass(frozen=True)
class FileAuditSink:
    path: Path = DEFAULT_PATH

    def write(self, line: AuditLine) -> None:
        write_line(line, self.path)
