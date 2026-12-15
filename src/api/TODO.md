---
description: "Open items of api: the security that a deployment needs."
tags: [todo, api, security]
timestamp: 2026-12-09T22:43:07Z
---

# TODO: api

**Bottom line:** 17 open items. Remove an item when it is done.

Each one blocks a deployment and a test with real data.

| Item | Why it is open | Who decides |
|---|---|---|
| Replace basic authentication with a sign-on | The API has one shared user and password (ADR 0015). Use the sign-on of the EHR (OIDC) or mutual TLS before a deployment | owner |
| Check the care relationship | No code checks that the user may read this patient (PDL 4 kap 1 §, HSLF-FS 2016:40). The EHR or the service must check it before the check runs | owner |
| Take the audit user from the token | `USER = "api-user"` in `src/api/app.py` is a constant. The audit line cannot tell who asked | owner |
| Give a coded exit for a missing TLS file | `require_tls` in `src/api/guard.py` refuses 1 path without the other, but no code checks that the files exist (`src/secure/AGENTS.md`: `secure` does not open the files). A path to a missing file stops `main` in `src/api/main.py` with a traceback, not with `bad_tls_config`. No test covers a missing file | owner |
| Limit the rate and the parallel calls | `Slots` in `create_app` (`src/api/app.py`) caps the model calls at the `limit.threads` of `models.yaml` and gives `model_busy` when all are in use. No limit on the request rate per caller exists (OWASP-06, NIS2). `Throttle` in `src/secure/auth.py` slows only wrong passwords. Ollama runs one call at a time, so 8 queued calls can pass the 10 s limit | owner |
| Turn off Swagger outside tests | `/docs` and `/openapi.json` are always on (the `FastAPI` app of `create_app` in `src/api/app.py`). Since ADR 0015 they need the login, but they show the API to each user | owner |
| Set server timeouts and a queue limit | uvicorn runs with its default timeouts. A slow client can hold a worker | owner |
| Warm the model again after a failed warm-up | The start warm-up runs one time. When the model comes up after the start, `/ready` gives 503 until a restart | owner |
| Keep the keys in a secret manager | `AUDIT_HMAC_KEY` comes from the shell. A new key needs a new `AUDIT_HMAC_KEY_ID` and a restart (ADR 0020). No tool changes the key | owner |
| Scan the new suppliers | `fastapi`, `uvicorn` and the packages that they pull in are new suppliers (NIS2). No scan ran, and the lock file was not reviewed | owner |
| Serve the Swagger files locally | `/docs` loads its script and style from `cdn.jsdelivr.net` with an unpinned version, and fonts from Google. These are suppliers that nobody declared, and their script runs on the page where a bundle is pasted | owner |
| Give each refusal its own audit result | The audit step of `src/pipeline/service.py` writes `result=bad_bundle` for each code in `INPUT_FAULTS` (`src/kernel/codes.py`), so a 413 and a 415 also write it. `AUDIT_RESULTS` in `src/audit/line.py` is inside the eval code hash, so a change needs a new eval run | owner |
| Name who reviews the audit log | [docs/runbook.md](../../docs/runbook.md) proposes the reviewer, a weekly interval and the retention, each `[Assumption]`. QA/RA must confirm them (HSLF-FS 2016:40, HSLF-04, HSLF-05) | QA/RA |
| Connect an API alert to the incident process | [docs/runbook.md](../../docs/runbook.md) gives the alert table and the incident path with the 72 h clock (NIS2-04). No code sends an alert yet, and QA/RA must confirm the path | owner |
| Decide the gates for real data | Real bundles need a DPIA and a legal basis (GDPR Art 9, OSL). Decide where the daily audit files of `out/` live and how long (ADR 0021). Never commit real data | owner |
| Keep CORS closed and add security headers | No CORS middleware and no security headers. A browser client needs both | owner |
| Add mutual TLS to the AI Gateway | The API accepts the AI Gateway route (ADR 0019), but the connection has no client certificate. Real data waits for mutual TLS | owner |
