---
description: "Guide to the resilience feature: the time limit of one call, the retry and the fallback chain."
tags: [agents, src, resilience]
timestamp: 2026-12-14T10:24:48Z
---

# resilience

**Bottom line:** `resilience` stops a slow call, runs a call again, goes along a chain of steps and skips a model that fails often. The caller gives each rule as a function, so the module knows no code of this app.

## Why

A slow model, a bad answer or a model fault must not stop a referral check. The time limit of 10 s comes from architecture decision record (ADR) [0002](../../docs/adr/0002-model-time-limit-10s.md). The fallback to the local model comes from ADR [0007](../../docs/adr/0007-model-choice-and-local-fallback.md). This feature serves R-M9 and R-M10.

`resilience` is a module of the operations layer of ADR [0013](../../docs/adr/0013-operations-layer.md). It imports only the standard library, and no package of this app. Thus a different project can copy this folder and give it a mapping.

## How

| File | What it holds |
|---|---|
| `limit.py` | `call_with_limit(fn, wait_s, errors, slots)`: one call in a thread, with a time limit. `Slots(policy)`: the cap of live threads |
| `retry.py` | `Wait`, `retry(fn, policy, clock, classify, deadline, on_retry)` and `first_good(steps, stop, on_next)` |
| `breaker.py` | `State`, `Breaker(policy, clock, on_change)` and `Breakers(policy, clock, on_change)`: one breaker for each key, with a lock |
| `config.py` | `RetryPolicy(tries, base_s, factor, cap_s, min_try_s)`, `BreakerPolicy(faults, cool_s)` and `LimitPolicy(threads)`: frozen dataclasses with `from_mapping(mapping)` and their checks. The pure function `backoff(policy, n)` |
| `codes.py` | The code strings of `resilience` |
| `errors.py` | The plain error classes. Each class has its code string in `code`. `CodeFault` also has the name of the error type in `kind` |
| `ports.py` | The `Clock` protocol with `monotonic` and `sleep` |
| `fakes.py` | `FakeClock`: a clock that moves only when a test sleeps |
| `__init__.py` | The public names. Import from `resilience` |
| `tests/` | The tests of the limit, the retry, the chain, the breaker, the configuration and the clock |

- **Time limit:** `call_with_limit` raises `TimedOut` when the call is late. It raises `CallFailed` when the call raises one of the listed errors.
- **Code fault:** when the call raises an error that is not in the list, the thread stops the wait at once. `call_with_limit` raises `CodeFault` with the code `model_error` and the name of the error type in `kind`. Python prints no traceback. The pipeline gives a degraded result with the failure `model_error` and writes the WARNING event `model_code_fault` with the field `error_type`. The breaker does not count a code fault, the retry stops and the chain does not go to the next model.
- **Thread cap:** when `slots` is given, each call takes one place before its thread starts. When no place is free, `call_with_limit` raises `Busy` (code `model_busy`) at once and starts no thread. The thread gives back its place when the call ends, not when the caller stops the wait. Thus a late call keeps its place, and the number of live threads never goes over `threads`.
- **Limit policy:** `threads` is 1 to 64, and the default is 8. A bad value or an unknown name raises `BadLimitPolicy`.
- **Retry:** `classify(error)` gives a `Wait`: `STOP`, `AT_ONCE` or `BACKOFF`. The value `STOP` raises the error. The value `AT_ONCE` retries with no sleep. The value `BACKOFF` sleeps `min(backoff(policy, n), deadline - now)` on `clock`, and then retries.
- **Retry limits:** a retry starts only when at least `min_try_s` is left after its sleep, and more than 0 s. Else `retry` raises the error, so a try with no time cannot hide the real fault as a time-out. `tries` counts the first call. After the last try, `retry` raises the last error. `on_retry(n, error, pause_s)` runs before each retry.
- **Backoff:** `backoff(policy, n)` gives `min(cap_s, base_s * factor ** (n - 1))`, the wait after try `n`. The value of `tries` is 1 to 10. The values of `base_s`, `cap_s` and `min_try_s` are 0 or more. The value of `factor` is 1 or more. A bad value or an unknown name raises `BadRetryPolicy`.
- **Chain:** `first_good` runs each step in order and gives the first good result. When `stop(error)` is true, the chain stops and raises the error. Else `on_next(index, error)` runs and the next step starts. The last step raises its error. An empty list of steps raises `ValueError`.
- **Breaker:** a breaker is closed, open or half-open. `faults` faults with no good call between them open it. An open breaker refuses each call for `cool_s`. Then it is half-open and lets 1 trial call run. A good call closes it. A failed trial opens it again.
- **Late fault:** a late fault of an open breaker does not change it.
- **Late success:** `enter()` gives the number of opens when it lets a call start, and `None` when it refuses the call. `success(opens)` closes the breaker only when the breaker did not open again after the call started. Thus a slow call that started before the open does not cut the cool-down short. `success()` with no value closes the breaker in each state.
- **State events:** the breaker calls `on_change(state)` after it opens (`State.OPEN`) and after a success closes an open or half-open breaker (`State.CLOSED`). `Breakers` gives `on_change(key, state)`. The call runs outside the lock. `resilience` writes no log line. The pipeline gives `breaker_event`. It writes the WARNING event `breaker_open` or the information (INFO) event `breaker_closed`, with the model name only.
- **Breaker policy:** `faults` is 1 to 100 and `cool_s` is more than 0. A bad value or an unknown name raises `BadBreakerPolicy`.
- **Breakers:** `Breakers.call(key, fn, counts)` raises `CircuitOpen` when the breaker of `key` is open. A good call gives its number of opens to `success`. When `counts(error)` is true, the error is a fault. Each other error releases the trial and does not change the count.
- **Glue:** the gateway gives the errors of a model call. The config package builds the `RetryPolicy` and the `BreakerPolicy` from the closed `resilience:` block of `models.yaml`. The pipeline gives the classify table, the stop function, the retry event `model_retry`, the fallback event and the breaker events. The retry and the fallback events use WARNING.
- **Classify table:** a bad schema retries at once. A model error retries with backoff. A time-out or an open breaker stops the retry and goes to the next attempt. A refusal stops the chain.
- **Slot set:** `api.create_app` puts one `Slots` in `pipeline.Deps`, built from the `limit` part of `models.yaml`. The gateway gives it to each call. `model_busy` is not a breaker fault and stops the retry. When `Deps.slots` is empty, no cap applies, as in a CLI run.
- **Breaker set:** `api.create_app` puts one `Breakers` in `pipeline.Deps`, so the breakers live for all checks of the API. When `Deps.breakers` is empty, each check makes a new set. Thus a CLI run makes one check and the breaker has no effect there. The breaker counts `time_out` and `model_error` for each model.
- **Imports:** the import-linter contract "resilience imports no package of this app" in `make lint-layers` stops a change that imports a package of this app.
- **Codes:** `src/pipeline/tests/test_operations.py` proves that each code in `codes.py` is a member of `kernel.Code`.
- **Clock:** `kernel.SystemClock` and `kernel.fakes.FixedClock` have `monotonic` and `sleep`, so they satisfy `Clock`. The protocol `kernel.Clock` keeps 2 methods, because ADR [0008](../../docs/adr/0008-ports-and-fakes.md) allows 1 or 2 methods for each port. Thus `pipeline.Deps` has a second field `timer` with the type `resilience.Clock`. The functions `cli.main` and `api.create_app` give it the system clock.
- **Configuration:** `resilience` reads no environment variable and no file.
- **Threads:** only `resilience` imports `threading`. The test `test_only_resilience_imports_threading` in `src/pipeline/tests/test_architecture.py` stops a different module that imports it.
- **Run:** `uv run pytest src/resilience -q`.

- **Patterns:** [docs/patterns.md](../../docs/patterns.md) gives the patterns of this module, their gates and the steps to extend them.

### Reuse in another project

Copy the folder `src/resilience/` to the source root of the other project. Card D1 proved that the copy imports and passes its tests with no other package of this app on the path.

1. Copy the 9 `.py` files and the folder `tests/`. Leave out `AGENTS.md` and `TODO.md`, or write new ones.
2. Add no third-party library. The module uses only the standard library. The tests use `pytest`.
3. Register the test mark `req` in the `pytest` configuration, or remove the marks.
4. Build the policies from a mapping, also `LimitPolicy.from_mapping({"threads": 8})`: `RetryPolicy.from_mapping({"tries": 3, "base_s": 0.5, "factor": 2, "cap_s": 2, "min_try_s": 1})` and `BreakerPolicy.from_mapping({"faults": 3, "cool_s": 30})`.
5. Give a `Clock` with `monotonic()` and `sleep(seconds)`. A test can use `resilience.fakes.FakeClock`.
6. Give the rules as functions: `classify(error)` returns a `Wait`, `stop(error)` and `counts(error)` return a flag. `on_change(key, state)` is optional and tells each open and close of a breaker.
7. Map each code of `codes.py` to a code of the host app: `time_out`, `model_error`, `bad_config`, `circuit_open` and `model_busy`.

- **Error codes:** each error class has its code string in `code`. The host app reads `error.code`, and must not compare the message text.
