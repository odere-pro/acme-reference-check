---
description: "Open items of resilience."
tags: [todo, src]
timestamp: 2026-12-14T10:24:48Z
---

# TODO: resilience

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add the backoff to `RetryPolicy` | A model fault gets no retry now. ADR 0014 adds `base_s`, `factor` and `cap_s`, and each sleep stays inside the 10 s limit | card C2 |
| Add the circuit breaker | A model that fails again and again gets each call. ADR 0014 adds `Breaker` with the states closed, open and half-open | card C3 |
