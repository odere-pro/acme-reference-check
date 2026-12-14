---
description: "The decision to add a local HTTP API with Swagger for tests, and to keep its security for a later change."
tags: [adr, docs, api]
timestamp: 2026-12-09T22:43:07Z
---

# ADR 0004: a local HTTP API for tests

**Bottom line:** the check gets a second entry point, an HTTP API with Swagger, in `src/api/`. It is for tests on this computer only. It binds to 127.0.0.1, uses a local model only and has no login. The security for a deployment is in [src/api/TODO.md](../../src/api/TODO.md).

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-09 |
| Requirement | R-M1, R-M8, R-M10 |
| Source | `docs/architecture.md` (the EHR calls the service); `src/cli/main.py` |
| Revised | [ADR 0015](0015-api-access.md), 2026-12-14 (Proposed) |

**Revised:** architecture decision record (ADR) [0015](0015-api-access.md) adds basic authentication and an optional pair of TLS files. The API still binds only to 127.0.0.1. The other decisions of this ADR do not change.

## Context

The CLI checks one file and stops. An electronic health record (EHR) calls a service, not a command. The owner wants to send bundles from Swagger, send many requests to find bottlenecks and send incomplete or corrupted bundles. The brief names Fast Healthcare Interoperability Resources (FHIR) R4 as the format. HL7 v2 is cut (tag `hl7`).

## Options

1. **No API.** Tests use the CLI only. The CLI cannot show the cost of many requests.
2. **FastAPI with uvicorn.** Swagger comes from the code. The output contract is the Pydantic model that the CLI uses.
3. **A full service with login, TLS and rate limits now.** This is the correct end state, but it needs decisions from the owner (sign-on, the care relationship, the hosting).

## Decision

Option 2, with a small minimum of security now.

- `POST /v1/check` takes one FHIR R4 Bundle as `application/fhir+json` or `application/json`. The body is the same text as the CLI stdout (`pipeline.render`).
- The API binds to 127.0.0.1 only. The host is a constant.
- The API does not start when the extract model is not on a local `ollama` route, or when `AUDIT_HMAC_KEY` is not set.
- A body over 1 MiB gives 413. Another media type gives 415. A bad bundle gives 422 with a closed `reason`.
- Each response and each error holds codes only, never request text. Each request writes one audit line, also on a failure.
- The audit `user` is the constant `api-user`.

## Consequences

- A test can send real bundles only on this computer, and only to the local model. Real data still needs the gates in `src/api/TODO.md` first.
- `pipeline` now builds the audit line for both entry points (`src/pipeline/trail.py`).
- The eval code hash covers only the code that the eval runs. A change in `src/api` does not need a new eval run.
- The API is not ready for a deployment. `src/api/TODO.md` lists the open security items.
