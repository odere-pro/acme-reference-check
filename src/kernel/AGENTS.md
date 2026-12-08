---
description: "Guide to the kernel feature, which holds the clock port and the types that each feature needs."
tags: [agents, kernel]
timestamp: 2026-12-14T01:13:29Z
---

# kernel

**Bottom line:** `kernel` holds the clock port, the error codes and the types that each feature needs. It imports no feature, so each feature can import it.

## Why

The core must not read the system clock directly. A test of a time limit then needs no wait, and a date never comes from a naive time. This serves R-M9 and architecture decision record (ADR) [0008](../../docs/adr/0008-ports-and-fakes.md).

## How

| File | What it holds |
|---|---|
| `ports.py` | The `Timer` port: `monotonic()` and `sleep()`. The `Clock` port adds `now()` to `Timer`. Each port has 2 methods or fewer |
| `clock.py` | `SystemClock` and `SYSTEM_CLOCK`, the real adapter. It is the only core file that reads the system clock |
| `fakes.py` | `FixedClock`, the fake for tests. It moves only when a test calls `advance()` or `sleep()`, and it records each wait in `sleeps` |
| `codes.py` | `Code`, the closed list of each error code and result code, the 6 fault groups, `CheckState`, the 4 end states of a check, and `CodedError`, the base of each error with a code and an optional reason |
| `tests/test_codes.py` | The test that each code except `ok` is in exactly 1 fault group |
| `tests/test_clock_contract.py` | The contract test. It runs the same assertions on both clocks |

- **Codes:** a new code is a new member of `Code`. A code string outside `codes.py` fails the literal gate in `test_architecture.py`, except `ok` and `error` (architecture decision record (ADR) [0010](../../docs/adr/0010-error-codes-and-end-states.md)). A new code also goes in 1 fault group. The tables of `cli` and `api` map the groups.
- **Rules:** `now()` gives a UTC time with its offset. `FixedClock` refuses a start without an offset and a step back. `SystemClock` and `FixedClock` refuse a negative sleep with `negative_sleep`. One contract test runs on both.
- **Imports:** none. `make lint-layers` stops an import of a feature.
- **Gate:** `src/pipeline/tests/test_architecture.py` stops a direct call to `time.monotonic`, `datetime.now` or `date.today` in a core module.
- **Run:** `uv run pytest src/kernel`.
