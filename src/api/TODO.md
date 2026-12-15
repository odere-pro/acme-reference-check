---
description: "Open items of api: the security that a deployment needs."
tags: [todo, api, security]
timestamp: 2026-12-09T22:43:07Z
---

# TODO: api

**Bottom line:** 6 open items. Remove an item when it is done.

Each one blocks a deployment and a test with real data.

| Item | Why it is open | Who decides |
|---|---|---|
| Turn off Swagger outside tests | `/docs` and `/openapi.json` are always on (the `FastAPI` app of `create_app` in `src/api/app.py`). Since ADR 0015 they need the login, but they show the API to each user | owner |
| Keep the keys in a secret manager | `AUDIT_HMAC_KEY` comes from the shell. A new key needs a new `AUDIT_HMAC_KEY_ID` and a restart (ADR 0020). No tool changes the key | owner |
| Scan the new suppliers | `fastapi`, `uvicorn` and the packages that they pull in are new suppliers (NIS2). No scan ran, and the lock file was not reviewed | owner |
| Serve the Swagger files locally | `/docs` loads its script and style from `cdn.jsdelivr.net` with an unpinned version, and fonts from Google. These are suppliers that nobody declared, and their script runs on the page where a bundle is pasted | owner |
| Set the client pair of the AI Gateway | The gateway route can send a client certificate (ADR 0019), but `models.production.yaml` names no pair and no code requires one. Real data waits for the pair from the AI Gateway team | owner |
| Keep CORS closed and add security headers | No CORS middleware and no security headers. A browser client needs both | owner |
