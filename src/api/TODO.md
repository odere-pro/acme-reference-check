---
description: "Open items of api: the security that a deployment needs."
tags: [todo, api, security]
timestamp: 2026-12-09T22:43:07Z
---

# TODO: api

**Bottom line:** 3 open items. Remove an item when it is done.

Each one blocks a deployment and a test with real data.

| Item | Why it is open | Who decides |
|---|---|---|
| Keep the keys in a secret manager | `AUDIT_HMAC_KEY` comes from the shell. A new key needs a new `AUDIT_HMAC_KEY_ID` and a restart (ADR 0020). No tool changes the key | owner |
| Scan the new suppliers | `fastapi`, `uvicorn`, `pyjwt`, the packages that they pull in and the vendored `swagger-ui-dist` 5.36.0 in `src/api/swagger/` are new suppliers (NIS2). No scan ran, and the lock file was not reviewed | owner |
| Set the client pair of the AI Gateway | The gateway route can send a client certificate (ADR 0019), but `models.production.yaml` names no pair and no code requires one. Real data waits for the pair from the AI Gateway team | owner |
