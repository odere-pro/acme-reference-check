---
description: "The decision on the resilience policy: retry with exponential backoff and a circuit breaker for each model, all inside the one limit of 10 s."
tags: [adr, docs]
timestamp: 2026-12-14T09:59:05Z
---

# ADR 0014: retry, backoff and a circuit breaker inside the 10 s limit

**Bottom line:** the `resilience` module will hold the time limit, the retry and the circuit breaker. A model error will retry with exponential backoff. A breaker will skip a model after repeated faults. Each retry and each sleep will stay inside the one limit of 10 s.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14 |
| Requirement | R-M9 |
| Source | `src/gateway/door.py`, `src/extract/step.py`, `src/pipeline/wiring.py`, `models.yaml`, [ADR 0002](0002-model-time-limit-10s.md), [ADR 0007](0007-model-choice-and-local-fallback.md) |

## Context

- `extract/step.py` retries a reply with a bad schema 2 times, with no wait.
- A model error does not retry. The chain goes to the fallback at once.
- A model that is down gets a new call on each check. In the API, each request then waits for the time-out of that model.
- The time-limit thread is in `gateway/door.py`. The fallback loop is in `pipeline/wiring.py`.

## Options

1. **Keep the current loops.** A model error goes to the fallback at once. A down model costs its time-out on each check.
2. **A retry library, such as `tenacity`.** The library gives backoff and stop rules. It adds a dependency and it does not know the one limit of 10 s.
3. **Pure functions in `resilience`.** `models.yaml` holds the policy values. `backoff(policy, n)` gives a number. `Breaker` keeps a state for each model. A fake clock tests both.

## Decision

Option 3. The code will obey these rules:

- `resilience.call_with_limit(fn, wait_s)` replaces `gateway.door._run`.
- `resilience.retry(fn, policy, clock, classify)` replaces the loop in `extract/step.py`. `extract()` makes one call and one parse.
- `resilience.first_good(steps, stop)` replaces the loop in `pipeline.wiring._extract`.
- `RetryPolicy(tries, base_s, factor, cap_s, min_try_s)` holds the policy. The pure function `backoff(policy, n)` gives the wait before try `n`.
- The classify table is glue of this app, in `pipeline`:

| Code | Action |
|---|---|
| `bad_schema` | Retry at once, 2 retries, as before |
| `model_error` | Retry with backoff |
| `time_out` | Stop. Go to the next attempt |
| `circuit_open` | Stop. Go to the next attempt |
| `pii_refused`, `host_refused` | Stop the chain. No fallback |

- Each sleep is `min(backoff, deadline - now)`. A retry never passes the limit of 10 s. Architecture decision record (ADR) [0002](0002-model-time-limit-10s.md) sets that limit.
- A retry starts only when at least `min_try_s` is left after its wait. Thus a try with no time cannot hide the real fault code as `time_out`.
- `Breaker(policy, clock)` has 3 states: closed, open and half-open. It uses a lock. It counts `time_out` and `model_error` for each model.
- `BreakerPolicy(faults, cool_s)` holds the breaker values. `faults` faults with no good call between them open the breaker. A refusal or a bad schema does not change the count. After `cool_s`, the half-open breaker lets 1 trial call run. A good trial closes the breaker. A failed trial opens it again.
- A late fault of an open breaker does not start the cool-down again.
- The breaker checks each try of a retry. Thus a failed trial ends its retry with `circuit_open`, and the audit line gives `circuit_open`.
- An open breaker skips the attempt with the reason `circuit_open`. The chain then goes to the fallback ([ADR 0007](0007-model-choice-and-local-fallback.md)).
- One set of breakers lives in `Deps`. Thus a breaker has an effect in the API only. A CLI run makes one check.
- A closed `resilience:` part of `models.yaml` holds the policy values ([ADR 0011](0011-configuration.md)). `config` builds the policy objects with `from_mapping`.
- Only `resilience` imports `threading`.

## Consequences

- A short model error gets a second chance before the fallback.
- A down model costs its time-out only until its breaker opens.
- The new code `circuit_open` needs a fault group and a row in each table of [ADR 0010](0010-error-codes-and-end-states.md).
- The loop gate of ADR 0007 moves to this ADR.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The backoff values | A table test of `backoff` in `make test` | One row gives a different wait |
| The breaker states | A table test of `Breaker` with a fake clock in `make test` | One fault count or one cool-down gives a different state |
| One fallback loop, in `resilience` | The chain gate `test_one_loop_runs_the_chain_and_the_chain_comes_from_config` in `test_architecture.py` in `make test` | `pipeline/wiring.py` names `fallback_model` or `REMOTE_SHARE`, or has more than 2 `except ExtractFailed` handlers |
| One thread owner | No gate. The reviewer checks it. `src/resilience/TODO.md` lists the missing gate | A module outside `resilience` imports `threading` |
| A retry stays inside the limit | An outcome test with `FixedClock` in `make test` | The sum of the calls and the sleeps passes 10 s |

Card B2 moved the loops to `resilience` and kept the chain gate of ADR 0007. Card C2 added `RetryPolicy`, `backoff` and its table test. Card C3 added `Breaker` and its table test, and set this ADR to Accepted. The table tests are in `src/resilience/tests/test_config.py` and `src/resilience/tests/test_breaker.py`. The limit test is `src/pipeline/tests/test_retry.py`.

**Reviewer checks:** the reviewer checks that a new code has a row in the classify table. The reviewer also checks that only `resilience` imports `threading`.
