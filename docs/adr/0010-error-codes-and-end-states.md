---
description: "The decision that each error code and each end state is a member of one closed enumeration in kernel. Each entry point maps them in one table."
tags: [adr, docs]
timestamp: 2026-12-14T00:40:59Z
---

# ADR 0010: error codes and end states

**Bottom line:** each error code will be a member of `kernel.Code`, and each end state of a check will be a member of `kernel.CheckState`. Each error extends `kernel.CodedError`. Each entry point maps the codes and the states in one table.

| Field | Value |
|---|---|
| Status | Proposed. It becomes Accepted when the codes card adds its gates |
| Date | 2026-12-14 |
| Requirement | R-M8 |
| Source | `src/pipeline/trail.py`, `src/pipeline/wiring.py`, `src/config/loader.py`, `src/gateway/door.py`, `src/api/app.py` |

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

- `kernel/codes.py` holds `Code(StrEnum)`, `CheckState(StrEnum)` and `CodedError(Exception)`.
- `CheckState` has 4 members: `ok`, `degraded`, `empty_text` and `refused`.
- Each error class extends `CodedError` and holds one `Code`.
- The values of the members stay the same strings as now. The audit line, the log and the output thus do not change.
- `cli` holds one table from `Code` and `CheckState` to the exit code. `api` holds one table to the HTTP status.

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

The codes card adds the 3 gates.

**Reviewer checks:** the reviewer checks that a new code has a clear name and that its value does not change the audit line.
