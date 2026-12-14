---
description: "The proposed decision to put the model digest in the eval record, and to compare the digest before each run."
tags: [adr, docs]
timestamp: 2026-12-14T19:28:03Z
---

# ADR 0018: bind the eval record to the model build

**Bottom line:** the eval record of each model will hold the digest of the model build. Each route except the local `ollama` route will need an eval record. `preflight` will get the digest through the gateway and compare it with the record. A different digest stops the start with `model_not_evaluated`.

| Field | Value |
|---|---|
| Status | Proposed |
| Date | 2026-12-14 |
| Requirement | R-M11 |
| Source | `src/config/schema.py`, `src/config/loader.py`, `src/gateway/clients.py`, `models.yaml`, `eval/evaltask/stamp.py`, [ADR 0007](0007-model-choice-and-local-fallback.md), [ADR 0011](0011-configuration.md) |

## Context

- `docs/architecture.md` (Release) says that a new model is a new release with a new eval run.
- The `Eval` record in `src/config/schema.py` holds `result`, `prompt` and `source`. It does not name the model build.
- `require_eval` in `src/config/loader.py` checks the `openrouter` kind only (`EVALUATED_KINDS`). The `ollama` route and the `openai_compatible` route have no check.
- A model name can point to new weights. For example, the Ollama tag in `models.yaml` can change when a person pulls the model again. A new build with the same name then passes the gate with no new eval run.
- The code hash of `eval/evaltask/stamp.py` covers the files of the repo. It does not cover the weights.

## Options

1. **Keep the name check.** The gate trusts the model name. A new build with the same name passes.
2. **A digest in the eval record, checked at the start.** `make eval` writes the digest of the build that it measured. `preflight` gets the digest of the build that the route serves now and compares the two values.
3. **A digest check on each call.** Each model reply gives its build. The check is exact, but most routes do not give the build in each reply, and the check adds time to each call.

## Decision

Option 2. The code will obey these rules:

- `Eval` gets the field `digest`. `make eval` writes the digest of the build that it measured.
- Each route kind except `ollama` needs an eval record with `result: pass`, the current prompt version and a digest. This includes `openai_compatible`.
- The local `ollama` route stays free of the record, because it is the fallback of each run ([ADR 0007](0007-model-choice-and-local-fallback.md)). The daily probe and `make eval` measure it.
- `preflight` gets the digest of the model through the gateway, with one function such as `model_digest()` in `src/gateway/clients.py`. No other module calls the model host (hard rule 2).
- A digest that is not equal to the record stops the start with `model_not_evaluated`. The code does not change.
- When a route cannot give a digest, the start stops with `model_not_evaluated`. The owner then decides the source of the digest for that route.
- The digest is a token. No log line and no audit line holds more than the token.

## Consequences

- A new model build needs a new eval run before it runs. The release rule of `docs/architecture.md` becomes a gate.
- `preflight` makes one more call through the gateway at the start. A check does not make this call.
- Each `openai_compatible` route needs an eval record before the start. `models.production.yaml` has no record yet, so its route stops until an eval run passes.
- `models.yaml` is in the eval code hash. The new field thus needs a new eval run.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| A different digest stops the start | Planned: a test with a fake digest source in `make test` | A digest that is not equal to the record lets `preflight` pass |
| Each route except `ollama` needs a record | Planned: a table test of `require_eval` in `make test` | A route kind other than `ollama` passes with no eval record |
| One model door | `src/gateway/tests/test_one_door.py` in `make test` | The digest call uses a model library or a URL outside `src/gateway/` |

This record becomes Accepted in the change that builds it (plan card C6).
