---
description: "The decision on ports: a narrow Protocol in the feature folder, with a real adapter, a fake and one contract test. Time comes from a clock port."
tags: [adr, docs]
timestamp: 2026-12-14T00:40:59Z
---

# ADR 0008: ports and fakes inside the feature folders

**Bottom line:** each dependency of the core on a file, a clock, a model or the audit log will go through a port. A port is a narrow `Protocol` in `<feature>/ports.py`. Each port has a real adapter, a fake in `<feature>/fakes.py` and one contract test that runs against both.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14, accepted 2026-12-14 with the time gate and the port gate |
| Requirement | R-M9, R-M10 |
| Source | `src/gateway/door.py`, `src/pipeline/wiring.py`, `src/audit/line.py`, `src/extract/step.py` |

## Context

`gateway.door.ModelClient` is the only port now. The tests replace the model with a fake through `ClientFactory`, and this keeps the tests fast and fixed. The other dependencies have no port:

- `audit.write_line` appends to a file, and `pipeline.trail.write_audit` calls it with a path.
- `extract`, `pipeline` and the entry points call `time.monotonic()` and `datetime.now()` directly.
- A test of a time-out must wait, or it must patch a module.

## Options

1. **No new ports.** The tests continue to patch modules. A patch breaks when a module moves.
2. **A dependency injection (DI) container.** The container finds each adapter by name. This adds a library and hides the wiring.
3. **Narrow ports inside the feature folders, wired by hand in `pipeline`.** Each port has 1 or 2 methods. The frozen `Deps` dataclass carries the adapters.

## Decision

Option 3. The features will obey these rules:

- A port is a `Protocol` in `<feature>/ports.py`. It has 1 or 2 methods.
- The feature that owns the data owns the port: `audit` owns `AuditSink`, `gateway` owns `ModelClient` and `kernel` owns `Clock`.
- A real adapter is a module of the same feature. `FileAuditSink` in `audit/line.py` is one.
- A fake is in `<feature>/fakes.py`. `MemoryAuditSink` and `FixedClock` are 2 fakes. The tests of each feature use the same fake.
- One contract test in `<feature>/tests/` runs the same assertions against the real adapter and the fake.
- The core gets time only from `kernel.Clock`. `Clock.now()` gives a UTC datetime with its offset. `Clock` extends `kernel.Timer` (`monotonic` and `sleep`), so `pipeline.Deps` carries one clock for each time reading and each wait.
- `pipeline` makes the adapters and puts them in `Deps`. Only `cli` and `api` select the real adapters.

The repo will not use a DI container, a generic repository, a saga, a state-machine library, a publish and subscribe library or a Result library. The app has one synchronous use case, one write and no shared state.

## Consequences

- A test of a time-out uses `FixedClock` and does not wait.
- The fake and the real adapter cannot drift, because one contract test runs against both.
- A new port costs 3 files: `ports.py`, `fakes.py` and one contract test.
- The regcheck anchor is `pipeline.trail.write_audit` (`audit_call` in `devkit.toml`). `pipeline.service` calls it in a `finally` block (HSLF-02).

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| Each port has a fake and a contract test | `test_architecture.py` in `make test` | A `ports.py` has no `fakes.py` next to it, or its feature has no `tests/test_*contract*.py` |
| The core gets time only from the clock port | `test_architecture.py` in `make test` | A core module calls `time.monotonic`, `time.time`, `datetime.now` or `date.today` |
| The core does no file access | `test_architecture.py` in `make test` | A core module calls `open`, `Path.read_text`, `Path.read_bytes` or `Path.open` |
| A port has a narrow interface | `test_architecture.py` in `make test` | A `Protocol` in a `ports.py` has more than 2 methods |

The time gate, the port gate and the narrow interface gate are in `src/pipeline/tests/test_architecture.py`. The configuration card of architecture decision record (ADR) [0011](0011-configuration.md) adds the file gate. The pattern-fix card moved `ModelClient` to `gateway/ports.py` and `ModelDoor` to `extract/ports.py`, each with a fake and a contract test. A gate now fails on a `Protocol` outside a `ports.py`. A property of a `Protocol` is data, so the narrow interface gate does not count it.

**Reviewer checks:** the reviewer checks that a contract test makes the same assertions on the fake and on the real adapter.
