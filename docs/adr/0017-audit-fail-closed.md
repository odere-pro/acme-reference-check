---
description: "The decision that a check gives no result when the audit line cannot be written."
tags: [adr, docs]
timestamp: 2026-12-14T20:30:00Z
---

# ADR 0017: no result without an audit line

**Bottom line:** when the audit line cannot be written, the check gives no result. The CLI exits 4 with `audit_write_failed`. The API gives HTTP 503 with `audit_unavailable`. The GP can still send the referral.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14 |
| Requirement | R-M10 |
| Source | `src/pipeline/service.py`, `src/pipeline/trail.py`, `src/cli/exits.py`, `src/api/status.py`, `src/api/app.py`, `docs/usage.md` |

## Context

- `pipeline.service.run` writes the audit line after the check. When the write fails, `run` gives `audit_write_failed` and no result text.
- The code already does this, but no decision record gives the choice. The tables of `docs/system-design.md` did not list exit 4 or HTTP 503. Only `docs/usage.md` told it.
- The check reads patient data. The patient data act (PDL) and the regulation `HSLF-FS 2016:40` require a log of each access to the record.
- The design says that the check never blocks the send (R-M9). A check with no result does not block the send. The GP only sees no findings.

## Options

1. **No result without an audit line (fail closed).** Each result that a GP sees has its audit line.
2. **A result with no audit line (fail open).** The GP sees the findings. A log event at the error level and a counter tell the operator.
3. **A buffer.** The check keeps the line in memory and writes it later. A crash loses the line, and the buffer adds state to the process.

## Decision

Option 1. The owner chose it on 2026-12-14. The code obeys these rules:

- A failed audit write gives no result text. The CLI prints `audit_write_failed` on stderr and exits 4.
- The API gives HTTP 503 with the body `{"error_code": "audit_unavailable"}`. The public code does not name the file.
- `pipeline.trail.record` writes the log event `audit_write_failed` with the request ID and the result code. The event holds no content.
- The codes `audit_write_failed` and `audit_unavailable` are in the audit fault group of `kernel` ([ADR 0010](0010-error-codes-and-end-states.md)).
- The send of the referral does not depend on the check. Thus R-M9 still holds.

## Consequences

- A full disk or a file with no write access stops each check. The GP gets no findings until the operator repairs the audit file.
- An audit outage is an alarm with the event `audit_write_failed` and the HTTP 503 count.
- The audit file is a dependency of the check. Its retention and its store need a decision by QA/RA (HSLF-05).

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The CLI gives no result | `src/cli/tests/test_cli.py::test_unwritable_audit_exits_4_and_prints_no_result` in `make test` | An unwritable audit path gives a result or an exit other than 4 |
| The API gives no result | `src/api/tests/test_api.py::test_unwritable_audit_gives_503_and_no_result` in `make test` | An unwritable audit path gives a status other than 503 or a result body |
| The service gives no text | `src/pipeline/tests/test_service.py` in `make test` | A failed write gives result text |
| Each audit code has a row | The exhaustive table tests `src/cli/tests/test_exits.py` and `src/api/tests/test_status.py` | An audit fault has no exit code or no HTTP status |

**Reviewer checks:** the reviewer checks that a change to `pipeline.service.run` does not give a result when the audit write fails.
