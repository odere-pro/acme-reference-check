---
description: "Open items of api: the security that a deployment needs."
tags: [todo, api, security]
timestamp: 2026-12-09T22:43:07Z
---

# TODO: api

**Bottom line:** 12 open items. Each one blocks a deployment and a test with real data. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add authentication | `src/api/app.py` has no login. Any process on this computer can call `POST /v1/check`. Use the sign-on of the EHR (OIDC) or mutual TLS | owner |
| Check the care relationship | No code checks that the user may read this patient (PDL 4 kap 1 §, HSLF-FS 2016:40). The EHR or the service must check it before the check runs | owner |
| Take the audit user from the token | `USER = "api-user"` in `src/api/app.py` is a constant. The audit line cannot tell who asked | owner |
| Add TLS | `src/api/main.py` runs plain HTTP on 127.0.0.1. Another host needs TLS | owner |
| Limit the rate and the parallel calls | No limit per caller (OWASP-06, NIS2). Ollama runs one call at a time, so many requests queue and pass the 10 s limit | owner |
| Turn off Swagger outside tests | `/docs` and `/openapi.json` are always on. They show the API to each caller | owner |
| Set server timeouts and a queue limit | uvicorn runs with its default timeouts. A slow client can hold a worker | owner |
| Add a readiness probe | `/health` does not check the model route. A probe must check it without referral text | owner |
| Keep the keys in a secret manager | `AUDIT_HMAC_KEY` comes from the shell. No rotation exists | owner |
| Scan the new suppliers | `fastapi`, `uvicorn` and their dependencies are new suppliers (NIS2). No scan ran | owner |
| Decide the gates for real data | Real bundles need a DPIA and a legal basis (GDPR Art 9, OSL). Decide where `out/audit.jsonl` lives and how long. Never commit real data | owner |
| Keep CORS closed and add security headers | No CORS middleware and no security headers. A browser client needs both | owner |
