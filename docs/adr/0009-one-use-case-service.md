---
description: "The decision that one use-case service runs a check and writes its audit line, and that the CLI and the API only map its outcome."
tags: [adr, docs]
timestamp: 2026-12-14T00:40:59Z
---

# ADR 0009: one use-case service for a check

**Bottom line:** `pipeline.service.run()` will be the only flow of a check. It writes the audit line before it gives the output. `cli` and `api` only change its `Outcome` into an exit code or an HTTP response.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14, changed 2026-12-14: the use-case service card added the service and its gates |
| Requirement | R-M10 |
| Source | `src/pipeline/service.py`, `src/cli/main.py`, `src/api/app.py`, `src/pipeline/trail.py` |

## Context

`cli/main.py` and `api/app.py` each contain the same steps:

1. Run the start check and the check.
2. Make the audit line with `check_line` or `failure_line`.
3. Write the audit line with `record`.
4. Catch an internal error, and write a failure line for it.
5. Measure the time with private `_now()` and `_ms()` helpers.

The rule "the audit line comes before the output" is thus in 2 places. A change to one copy can leave the other copy unchanged.

## Options

1. **Keep 2 copies.** Each entry point stays readable alone, but the rule can drift.
2. **A shared helper for each step.** The order of the steps stays in each entry point.
3. **One use-case service.** The service does all the steps in the correct order and gives one `Outcome`.

## Decision

Option 3. The code will obey these rules:

- `pipeline/service.py` holds `run(prepare, trail, started) -> Outcome`. The entry point gives `prepare`, which loads the referral and the `Deps`. `Trail` holds the audit key, the user, the sink and the clock.
- `Outcome` holds the audit line, the result, the output text and an optional reason. The result is a `CheckState` or a `Code`.
- `run()` writes the audit line through the `AuditSink` port (architecture decision record (ADR) [0008](0008-ports-and-fakes.md)) before it gives the output.
- If the audit write fails, `Outcome` has no output text.
- `cli` changes `Outcome` into stdout and an exit code. `api` changes `Outcome` into an HTTP response. Each one uses one table ([ADR 0010](0010-error-codes-and-end-states.md)).
- `cli` and `api` do not call `check`, `check_line`, `failure_line` or `record` directly.

## Consequences

- The audit rule of R-M10 is in one function, and 1 outcome test for each entry point proves it.
- The entry points get shorter. The `_now()` and `_ms()` copies go away.
- A new entry point, such as a batch run, gets the audit rule without new code.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The audit line comes before the output | The outcome tests of `cli` and `api` in `make test` | A failed audit write gives output, or does not give exit code 4 or HTTP status 503 |
| The entry points use only the service | `make lint-layers`, an `import-linter` contract | `cli` or `api` imports a module of `pipeline` other than `pipeline.service` |

The use-case service card added both gates. The outcome tests already existed: `test_unwritable_audit_exits_4_and_prints_no_result` and `test_unwritable_audit_gives_503_and_no_result`. An unexpected error now gives exit 1 and only its code on stderr. Before, the command line stopped with a stack trace.

**Reviewer checks:** none.
