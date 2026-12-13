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
| Date | 2026-12-13 |
| Requirement | R-M4, R-M9 |
| Source | `models.yaml`, `src/config/loader.py`, `src/pipeline/wiring.py` |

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
5. If an OpenRouter model has no eval record with `result: pass` on the prompt version of the code, the code is `model_not_evaluated`.

The fallback:

- An OpenRouter model gets 6 s of the 10 s limit ([ADR 0002](0002-model-time-limit-10s.md)).
- A fault, a time-out at 6 s or a bad answer after 2 retries starts the fallback. The local default model answers in the rest of the 10 s.
- A refusal (`pii_refused`, `host_refused`) stops the check. No fallback follows.
- If the local model also fails, the check gives the rules-only result with `degraded: true`.
- The local model has no fallback model. Its fault gives the rules-only result.
- The log event `model_fallback` names the 2 models and the fault code.

## Consequences

- `models.yaml` lists 4 models: the local default and the 3 OpenRouter models that passed the eval: `gpt-6.2-sol`, `gemini-3.8-flash` and `gemini-4-neon`. The 3 have closed weights. Use them with synthetic data only.
- `gemini-4-neon` had a call p95 of 9.9 s. With 6 s it often falls back to the local model.
- A new OpenRouter model needs an eval run first. Then add its `eval` record to `models.yaml`.
- A new prompt version stops each OpenRouter model until a new eval run passes.
- The output and the audit line name the model that gave the result. After a fallback, that is the local model.
