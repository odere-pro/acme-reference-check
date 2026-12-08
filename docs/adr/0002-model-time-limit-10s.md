---
description: "The decision to set the model time limit to 10 s, with the rules-only result after it."
tags: [adr, docs]
timestamp: 2026-12-08T15:31:44Z
---

# ADR 0002: model time limit of 10 s

**Bottom line:** the model step has a time limit of 10 s. After 10 s the check gives the rules-only result with `degraded: true`. The input pack records a limit of 4 s, and every warm call fell back.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-08 |
| Requirement | R-M9 |
| Source | `spec/02-compiled-spec.md`, notes on the Musts; `spec/04-models.md` |

## Context

The GP runs the check immediately before the GP sends the referral. The check must never block the send. A slow model must give a rules-only result, not a wait.

The input pack records a limit of 4 s. Every warm call of the local model passed 4 s and fell back to rules-only. Thus that eval measured the rules, not the model. The first cold call took 8.1 s.

## Options

1. **4 s.** Fast for the GP. With 4 s, every warm call fell back.
2. **10 s.** The local model answers warm calls in time. A cold call of 8.1 s also fits.
3. **No limit.** The check can block the send. This breaks R-M9.

## Decision

Option 2: 10 s for the whole model step, retries included.

- The gateway holds the step limit, not a prompt. `defaults.timeout_s: 8` in `models.yaml` is the limit of one call. The step limit of 10 s caps all calls and retries.
- A call that passes the limit stops. The check then gives the rules-only result with `degraded: true` and exit 0.
- A chain step has its own switch time from `roles.extract.chains`. The whole step still stops at 10 s.
- Tests use a hanging fake model and a short limit. No test waits 10 s.

## Consequences

- The eval measures the model, not the fallback.
- A GP can wait up to 10 s in the worst case. The target p95 latency stays 2 s. Stage 8 reports the measured p95.
- `medgemma2:e4b` has 20 of 100 calls over 10 s. Thus it is not the default.
- Warm the model before a demo. A cold call is close to the limit.
