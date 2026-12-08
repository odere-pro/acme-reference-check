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
from typing import Any

KEY_ENV = "AUDIT_HMAC_KEY"
EXIT_AUDIT_KEY_MISSING = 3
DEFAULT_PATH = Path("out/audit.jsonl")
TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/+-]{0,99}")
HEX64_RE = re.compile(r"[0-9a-f]{64}")
TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
RESULTS = frozenset({"ok", "pii_refused", "bad_bundle", "bad_checklist", "error"})
TOKEN_FIELDS = ("request_id", "user", "rules", "prompt", "model", "route")
HASH_FIELDS = ("patient_ref", "in_hash", "out_hash")
COUNT_FIELDS = ("n_findings", "latency_ms")


class AuditKeyMissing(Exception):
    code = "audit_key_missing"
    exit_code = EXIT_AUDIT_KEY_MISSING

    def __init__(self) -> None:
        super().__init__(self.code)


class AuditFieldError(ValueError):
    code = "audit_bad_field"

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
        checks = (
            [("ts", TS_RE.fullmatch(str(self.ts)) is not None)]
            + [(name, TOKEN_RE.fullmatch(str(getattr(self, name))) is not None) for name in TOKEN_FIELDS]
            + [(name, HEX64_RE.fullmatch(str(getattr(self, name))) is not None) for name in HASH_FIELDS]
            + [(name, _is_count(getattr(self, name))) for name in COUNT_FIELDS]
            + [("degraded", isinstance(self.degraded, bool)), ("result", self.result in RESULTS)]
        )
        for name, good in checks:
            if not good:
                raise AuditFieldError(name)

    @classmethod
    def build(cls, *, ts: datetime, **fields: Any) -> AuditLine:
        return cls(ts=_stamp(ts), **fields)

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=True, separators=(",", ":"))


def _is_count(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


AUDIT_FIELDS = tuple(AuditLine.__dataclass_fields__)


def write_line(line: AuditLine, path: Path = DEFAULT_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line.to_json() + "\n")
