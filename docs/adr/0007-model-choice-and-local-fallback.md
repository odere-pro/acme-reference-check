---
description: "The decision on the model choice: the local model by default, an evaluated OpenRouter model on request, and the local model as its fallback."
tags: [adr, docs]
timestamp: 2026-12-13T20:28:29Z
---

# ADR 0007: model choice and local fallback

**Bottom line:** this architecture decision record (ADR) sets the model choice. The local model runs by default. An OpenRouter model runs only on request and only after it passed the eval. When the OpenRouter model fails, the local model answers.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-13, changed 2026-12-14: the fallback chain as data, the end states and the gates |
| Requirement | R-M4, R-M9 |
| Source | `models.yaml`, `src/config/loader.py`, `src/pipeline/wiring.py`, `src/pipeline/tests/test_architecture.py` |
| Revised | [ADR 0014](0014-resilience-policy.md), 2026-12-14 (Proposed) |

**Revised:** [ADR 0014](0014-resilience-policy.md) moves the fallback loop to `resilience.first_good` and the loop gate to ADR 0014. An open circuit breaker also starts the fallback. The model choice and the chain as data do not change.

## Context

The owner uses 2 kinds of model: the local model on Ollama, and an OpenRouter model for a better result. Each model gets the same prompt and must give the same JSON schema. Code checks each answer the same way. Thus a model can replace another only when the eval shows that it gives results as good or better.

## Options

1. **Local only.** Simple, but no better model is possible.
2. **Any OpenRouter model.** Simple, but no eval record, no heritage record and no provider pin for zero data retention (ZDR).
3. **Local by default. An evaluated OpenRouter model on request, with the local model as its fallback.**

## Decision

Option 3.

| Variable | CLI option | Empty value |
|---|---|---|
| `REFGAP_PROVIDER` | `--provider` | `local` |
| `REFGAP_MODEL` | `--model` | the `default_model` of the route |

The start check stops the start in this order:

1. If the route is not in `models.yaml`, the code is `bad_config`.
2. If no model is set and the route has no `default_model`, the code is `model_missing`. The `openrouter` route has no default model.
3. If the model is not listed or is on another route, the code is `bad_config`.
4. If the route has a key name and the key is empty, the code is `key_missing`. No default key.
5. If an OpenRouter model has no eval record with `result: pass` for the prompt version in use, the code is `model_not_evaluated`.

The fallback:

- An OpenRouter model gets 6 s of the 10 s limit ([ADR 0002](0002-model-time-limit-10s.md)).
- A fault, a time-out at 6 s or a bad answer after 2 retries starts the fallback. The local default model answers in the rest of the 10 s.
- A refusal (`pii_refused`, `host_refused`) stops the check. No fallback follows.
- If the local model also fails, the check gives the rules-only result with `degraded: true`.
- The local model has no fallback model. Its fault gives the rules-only result.
- The log event `model_fallback` names the 2 models and the fault code.

### The fallback chain as data

This part is Accepted since 2026-12-14. The fallback chain card added its gates.

- `config.attempts(config, run, time_limit_s)` gives an ordered tuple of `Attempt(model, budget_s)`. It is a pure function. It uses `fallback_model` and `REMOTE_SHARE`, which is now in `config`.
- Each attempt gets the smaller of its budget and the rest of the one limit.
- A local run gets 1 attempt with the full 10 s. An OpenRouter run gets 2 attempts: the OpenRouter model with 6 s, then the local default model with the rest of the 10 s.
- `pipeline` runs the attempts in one loop. A refusal stops the loop. A fault goes to the next attempt.
- When no attempt is left, the end state is `degraded` ([ADR 0010](0010-error-codes-and-end-states.md)). The values of the audit line do not change.
- The loop gets the time from the `kernel.Clock` port ([ADR 0008](0008-ports-and-fakes.md)).
- A third model in the chain is one more `Attempt`. It needs no new branch in the code.

## Consequences

- `models.yaml` lists 4 models: the local default and the 3 OpenRouter models that passed the eval: `gpt-6.2-sol`, `gemini-3.8-flash` and `gemini-4-neon`. The 3 have closed weights. Use them with synthetic data only.
- `gemini-4-neon` had a call p95 of 9.9 s. With 6 s it often falls back to the local model.
- A new OpenRouter model needs an eval run first. Then add its `eval` record to `models.yaml`.
- A new prompt version stops each OpenRouter model until a new eval run passes.
- The output and the audit line name the model that gave the result. After a fallback, that is the local model.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The start check stops a bad selection | The tests of `config` in `make test` | A bad route, a missing model, a missing key or a model without eval does not stop the start |
| A slow model gives the rules-only result | H4, `test_outcome_hanging_model_gives_degraded_result` | A hanging model does not give `degraded: true` within the 10 s limit |
| The chain is data | A table test of `config.attempts()` in `make test` | One run kind gives a different model order or a different time share |
| One loop runs the chain | `test_architecture.py` in `make test` | `pipeline/wiring.py` names `fallback_model` or `REMOTE_SHARE`, or has more than 2 `ExtractFailed` handlers: the loop and the degraded result |
| A refusal stops the chain | A test in `make test` | `pii_refused` or `host_refused` starts the fallback |

The fallback chain card added the table test and the loop gate. The refusal gate is `test_refused_openrouter_call_gives_no_fallback`. H4 still uses the real clock. The gateway waits for the model on a thread in real time, and the clock port does not control that wait.

**Reviewer checks:** the reviewer checks that a new model in `models.yaml` has its eval record before its route gets a fallback.
