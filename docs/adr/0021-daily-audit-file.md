---
description: "The decision to write the default audit log as one file for each UTC day."
tags: [adr, docs]
timestamp: 2026-12-14T21:40:00Z
---

# ADR 0021: one audit file for each day

**Bottom line:** by default, the audit log is one file for each UTC day, `out/audit-<day>.jsonl`. An explicit `--audit` path, or the `audit` argument of `create_app`, still gives one file. Decision S25 in `spec/02-decisions.md` sets the retention to 10 years for the synthetic prototype. The store and the retention for real data wait for a new decision (HSLF-05).

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14 |
| Requirement | R-M10 |
| Source | `src/audit/line.py`, `src/cli/main.py`, `src/api/app.py`, `docs/runbook.md`, [ADR 0017](0017-audit-fail-closed.md), design gap 10 of the December agent review |

## Context

- `FileAuditSink` appends each line to one file, `out/audit.jsonl` (decision S10). The file grows with no limit.
- `docs/architecture.md` says that a larger volume needs a rotation of the audit log and a store.
- `docs/runbook.md` proposed a retention of 10 years `[Assumption]`. Decision S25 later set this value for the synthetic prototype (HSLF-05). No code deletes or moves an audit file.
- The audit line holds its time `ts` in UTC.

## Options

1. **Keep one file.** Simple, but the file has no limit, and the retention cannot act on a part of it.
2. **One file for each UTC day.** The sink takes the day from the `ts` of the line. A retention task can then move or delete whole files.
3. **A file of a maximum size.** The size rotation needs a lock and a counter, and a file then holds no clear time span.

## Decision

Option 2. The code obeys these rules:

- `DailyAuditSink` writes each line to `audit-<day>.jsonl` in its folder. The day is the first 10 characters of `ts`, so the line and the file always agree.
- With no path, `audit_sink` gives the daily sink in `out/`. An explicit path gives `FileAuditSink` with one file, as before.
- A daily file has mode 0600, like each audit file.
- The sink deletes no file and moves no file. The retention and the store wait for QA/RA.

## Consequences

- A reviewer reads the lines of one day in one file (HSLF-04).
- A retention task can work on whole files. No such task exists yet.
- The tests use an explicit path, so they keep one file.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| Each UTC day gets its own file | `src/audit/tests/test_daily_file.py` in `make test` | 2 days write to 1 file |
| The daily sink obeys the sink contract | `src/audit/tests/test_sink_contract.py` in `make test` | A daily write loses a line or a failed write passes |
| The CLI default writes the file of the day | `src/cli/tests/test_daily_audit.py` in `make test` | The CLI with no `--audit` writes `out/audit.jsonl` |
