---
description: "The time of the model step: a hard limit of 10 s, a target of 2 s, and 6 s for OpenRouter."
tags: [adr, docs]
timestamp: 2026-12-08T15:31:44Z
---

# ADR 0002: model time limit of 10 s and target of 2 s

**Bottom line:** the model step stops at 10 s. After 10 s the check gives the rules-only result with `degraded: true`. The 10 s value is a hard limit, not the target. The target for a warm check is 2 s at the 95th percentile (p95).

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-08, changed 2026-12-13 and 2026-12-14 |
| Requirement | R-M9 |
| Source | `spec/02-compiled-spec.md`, notes on the Musts; `spec/04-models.md`; `src/gateway/door.py`; `src/config/loader.py` |
| Revised | [ADR 0014](0014-resilience-policy.md), 2026-12-14 (Proposed) |

**Revised:** architecture decision record (ADR) [0014](0014-resilience-policy.md) adds a retry with backoff and a circuit breaker. Each retry and each sleep stay inside the 10 s limit of this ADR. The decision of this ADR does not change.

## Context

The general practitioner (GP) runs the check immediately before the GP sends the referral. The check must never stop the send. A slow model must give a rules-only result, not a wait.

The input pack records a limit of 4 s. Every warm call of the local model passed 4 s and fell back to rules-only. Thus that eval measured the rules, not the model. The first cold call took 8.1 s.

## Two values, two meanings

| Value | Meaning | Who checks it |
|---|---|---|
| 2 s | The target. A warm check gives its result in 2 s or less at p95. The latency budget in `docs/architecture.md` adds up to it | The eval reports `p95_latency_s`. The audit line holds `latency_ms` |
| 10 s | The hard limit of the model step, retries and the local fallback included. After it, the check gives the rules-only result | The gateway (`TIME_LIMIT_S` in `src/gateway/door.py`) |
| 6 s | The part of the 10 s for an OpenRouter model. Then the local model gets the rest | `REMOTE_SHARE` (0.6) in `src/config/loader.py`, used by `config.attempts` ([ADR 0007](0007-model-choice-and-local-fallback.md)) |

The eval allows 60 s for each call. That value only measures a model. It is not a product limit.

## Options

1. **4 s.** Fast for the GP. With 4 s, every warm call fell back.
2. **10 s.** The local model answers warm calls in time. A cold call of 8.1 s also fits.
3. **No limit.** The check can stop the send. This breaks R-M9.

## Decision

Option 2: 10 s for the whole model step.

- The gateway holds the limit, not a prompt. A caller can lower the limit, never raise it.
- The limit covers each call, the 2 retries on a bad answer, and the local fallback.
- A run on OpenRouter gives OpenRouter 6 s. The local model gets the rest, 4 s or more.
- A call that passes the limit stops. The gateway stops the wait, and the model server also stops the call: `Gateway.call` gives the rest of its limit to `ModelClient.complete` as `timeout_s`. `AgentClient` puts this value in the `timeout` of the model settings, thus the HTTP request stops at the same time. The check then gives the rules-only result with `degraded: true` and exit 0.
- Tests use a hanging fake model and a short limit. No test waits 10 s.

## Consequences

- The eval measures the model, not the fallback.
- A GP waits 10 s in the worst case. The normal path aims at 2 s. On 2026-12-13 the warm local call took 1.8 s at p95 (`eval/RESULTS.md`).
- A cold local call takes about 8 s. After an OpenRouter fault, only 4 s or more are left. Thus warm the local model before you use OpenRouter with the fallback.
- `medgemma2:e4b` had 20 of 100 calls over 10 s. Thus it is not the default.
