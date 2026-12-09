---
description: "Open items of gateway."
tags: [todo, gateway]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: gateway

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Correct the fallback text | `AGENTS.md` line 27 says that the gateway tries the next model of the chain. `extract` in `src/extract/step.py` line 93 passes no `chain`, so `role_models` gives the primary model only. A `GatewayTimeout` never starts a next model | owner |
