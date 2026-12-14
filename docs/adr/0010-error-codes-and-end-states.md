---
description: "The decision that each error code and each end state is a member of one closed enumeration in kernel. Each entry point maps them in one table."
tags: [adr, docs]
timestamp: 2026-12-14T00:40:59Z
---

# ADR 0010: error codes and end states

**Bottom line:** each error code will be a member of `kernel.Code`, and each end state of a check will be a member of `kernel.CheckState`. Each error extends `kernel.CodedError`. Each entry point maps the codes and the states in one table.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14, changed 2026-12-14: the tables card added the fault groups and the 2 tables. The use-case service card added `CheckState` |
| Requirement | R-M8 |
| Source | `src/kernel/codes.py`, `src/cli/exits.py`, `src/api/status.py`, `src/audit/line.py`, `src/pipeline/trail.py`, `src/pipeline/wiring.py`, `src/config/loader.py`, `src/gateway/door.py`, `src/api/app.py` |

## Context

The codes are now loose strings in many modules:

- `pipeline/trail.py` has `FAULT_CODES`, and `pipeline/wiring.py` has `REFUSALS`, `NO_MODEL` and `RULES_ONLY`.
- `api/app.py` has `HTTP_CODES`.
- `BadBundle`, `ConfigError`, `AuditKeyMissing`, `GatewayError` and `ExtractFailed` each define their own `code`, and some define an `exit_code`.

A typo in a code string passes the type check and the tests. The audit line, the log and the output can then show different labels.

## Options

1. **Keep the strings.** Each module keeps its constants.
2. **One enumeration for each feature.** The codes stay near their feature, but the entry points must import each enumeration.
3. **One closed enumeration in `kernel`.** All features and both entry points use the same members.

## Decision

Option 3. The code will obey these rules:

- `kernel/codes.py` holds `Code(StrEnum)` and `CodedError(Exception)`. The use-case service card added `CheckState(StrEnum)`.
- `audit/line.py` builds the list of audit results from `Code` members. It holds no code strings.
- `CheckState` has 4 members: `ok`, `degraded`, `empty_text` and `refused`.
- Each error class extends `CodedError` and holds one `Code`.
- The values of the members stay the same strings as now. The audit line, the log and the output thus do not change.
- `kernel` puts each code except `ok` in exactly 1 fault group: model, start, input, HTTP, audit or code faults.
- `cli/exits.py` holds one table from `Code` to the exit code. `api/status.py` holds one table from `Code` to the HTTP status. Each table maps the fault groups.
- An error class has no `exit_code` and no HTTP status. The entry point gets each value from its table.
- The use-case service card of architecture decision record (ADR) [0009](0009-one-use-case-service.md) added the rows of `CheckState` to the 2 tables.

## Consequences

- `mypy --strict` finds a wrong code.
- A new code needs a row in the 2 tables, or the exhaustive test fails.
- `kernel` imports no feature, so each feature can import it.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| A code is a member of `Code` | `test_architecture.py` in `make test` | A string literal with the value of a `Code` member is outside `kernel/codes.py` and outside the tests |
| Each code and each state has a row in each table | An exhaustive test in `make test` | A member of `Code` or `CheckState` has no row in the `cli` table or in the `api` table |
| Each error has a code | `mypy --strict` in `make type` | An error class sets `code` to a value that is not a `Code` |

The codes card added the first gate and the third gate. The tables card added the exhaustive test for `Code`, with a test that the fault groups do not overlap. The use-case service card added the rows of `CheckState`.

The pattern-fix card made `AuditFieldError` a `CodedError`, removed the unused code `gateway_error` and built the audit results from the fault groups. A bad audit field now gives `audit_bad_field` and one failure line. The CLI refuses a user ID that is not a token with `bad_request` (exit 2).

The literal gate skips 2 values: `ok` and `error`. These are plain words, and a health answer or a log outcome also uses `ok`. The code uses `Code.OK` and `Code.INTERNAL_ERROR` for them, but no gate can find a plain `"ok"`.

**Reviewer checks:** the reviewer checks that a new code has a clear name and that its value does not change the audit line.
