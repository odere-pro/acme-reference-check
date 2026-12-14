"""An audit line holds IDs, codes, counts, hashes and times. It holds no free text."""

from __future__ import annotations

import uuid
from datetime import datetime

from audit import AuditLine, AuditSink, AuditWriteFailed, patient_ref_hash, sha256_text
from extract import PROMPT_VERSION
from kernel import Code
from observe import event
from pipeline.wiring import NO_MODEL, Checked

PII_REFUSED = Code.PII_REFUSED
FAULT_CODES = frozenset(
    {Code.PII_REFUSED, Code.TIME_OUT, Code.MODEL_ERROR, Code.CIRCUIT_OPEN, Code.BAD_SCHEMA, Code.HOST_REFUSED}
)
UNKNOWN_FAULT = Code.INTERNAL_ERROR


def _result(failure: str | None) -> str:
    if failure is None:
        return Code.OK
    return failure if failure in FAULT_CODES else UNKNOWN_FAULT


def record(line: AuditLine, sink: AuditSink) -> None:
    """Write the audit line, then log the check with the same random check ID. A failed write is logged and raised."""
    try:
        sink.write(line)
    except AuditWriteFailed:
        event(Code.AUDIT_WRITE_FAILED, request_id=line.request_id, result=line.result)
        raise
    event(
        "check_done",
        request_id=line.request_id,
        result=line.result,
        model=line.model,
        route=line.route,
        degraded=line.degraded,
        n_findings=line.n_findings,
        latency_ms=line.latency_ms,
    )


def check_line(checked: Checked, key: bytes, user: str, out_text: str, latency_ms: int, now: datetime) -> AuditLine:
    output = checked.output
    return AuditLine.build(
        ts=now,
        request_id=uuid.uuid4().hex,
        user=user,
        patient_ref=patient_ref_hash(key, checked.patient_ref),
        rules=output.versions.rules,
        prompt=output.versions.prompt,
        model=output.versions.model,
        route=checked.route,
        degraded=output.degraded,
        n_findings=len(output.findings),
        latency_ms=latency_ms,
        in_hash=sha256_text(checked.fenced),
        out_hash=sha256_text(out_text),
        result=_result(checked.failure),
    )


def failure_line(code: str, key: bytes, user: str, latency_ms: int, now: datetime) -> AuditLine:
    return AuditLine.build(
        ts=now,
        request_id=uuid.uuid4().hex,
        user=user,
        patient_ref=patient_ref_hash(key, ""),
        rules=NO_MODEL,
        prompt=PROMPT_VERSION,
        model=NO_MODEL,
        route=NO_MODEL,
        degraded=False,
        n_findings=0,
        latency_ms=latency_ms,
        in_hash=sha256_text(""),
        out_hash=sha256_text(""),
        result=code,
    )
