---
description: "Guide to the resilience feature: the time limit of one call, the retry and the fallback chain."
tags: [agents, src]
timestamp: 2026-12-14T10:24:48Z
---

# resilience

**Bottom line:** `resilience` gives 3 functions: `call_with_limit` stops a slow call, `retry` runs a call again and `first_good` goes along a chain of steps. The caller gives each rule as a function, so the module knows no code of this app.

## Why

A slow model, a bad answer or a model fault must not stop a referral check. The time limit of 10 s comes from architecture decision record (ADR) [0002](../../docs/adr/0002-model-time-limit-10s.md). The fallback to the local model comes from ADR [0007](../../docs/adr/0007-model-choice-and-local-fallback.md). This feature serves R-M10.

`resilience` is a module of the operations layer of ADR [0013](../../docs/adr/0013-operations-layer.md). It imports only the standard library, and no package of this app. Thus a different project can copy this folder and give it a mapping.

## How

| File | What it holds |
|---|---|
| `limit.py` | `call_with_limit(fn, wait_s, errors)`: one call in a thread, with a time limit |
| `retry.py` | `retry(fn, policy, clock, classify)` and `first_good(steps, stop, on_next)` |
| `config.py` | `RetryPolicy`: a frozen dataclass with `from_mapping(mapping)` and the check of the retry count |
| `codes.py` | The code strings of `resilience` |
| `errors.py` | The plain error classes. Each class has its code string in `code` |
| `ports.py` | The `Clock` protocol with `monotonic` and `sleep` |
| `fakes.py` | `FakeClock`: a clock that moves only when a test sleeps |
| `__init__.py` | The public names. Import from `resilience` |
| `src/resilience/tests/` | The tests of the limit, the retry, the chain, the configuration and the clock |

- **Time limit:** `call_with_limit` raises `TimedOut` when the call is late. It raises `CallFailed` when the call raises one of the listed errors.
- **Retry:** `classify(error)` gives a wait in seconds or `None`. `None` stops the retry and raises the error. A wait of 0 retries at once. A positive wait calls `clock.sleep`. After the last retry, `retry` raises the last error.
- **Chain:** `first_good` runs each step in order and gives the first good result. When `stop(error)` is true, the chain stops and raises the error. Else `on_next(index, error)` runs and the next step starts. The last step raises its error. An empty list of steps raises `ValueError`.
- **Glue:** `gateway` gives the errors of a model call. `pipeline` gives the classify function, the stop function and the fallback event. A bad schema gets 2 retries at once on the same model. A refusal stops the chain.
- **Imports:** the import-linter contract "resilience imports no package of this app" in `make lint-layers` stops a change that imports a package of this app.
- **Codes:** `src/pipeline/tests/test_operations.py` proves that each code in `codes.py` is a member of `kernel.Code`.
- **Clock:** `kernel.SystemClock` and `kernel.fakes.FixedClock` have `monotonic` and `sleep`, so they satisfy `Clock`. The protocol `kernel.Clock` keeps 2 methods, because ADR [0008](../../docs/adr/0008-ports-and-fakes.md) allows 1 or 2 methods for each port. Thus `pipeline.Deps` has a second field `timer` with the type `resilience.Clock`. The functions `cli.main` and `api.create_app` give it the system clock.
- **Configuration:** `resilience` reads no environment variable and no file.
- **Run:** `uv run pytest src/resilience -q`.
