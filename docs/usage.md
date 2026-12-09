---
description: "The guide for users: what the referral check does, and how to run the CLI and the API."
tags: [docs, api, cli]
timestamp: 2026-12-09T22:43:07Z
---

# Guide: the referral check

**Bottom line:** the referral check reads a draft GP referral and the patient record. It lists the elements that the receiving unit needs and the referral does not have. Each finding shows its evidence. You run it as a command (`refgap check`) or as a local HTTP API with Swagger (`refgap-api`). All data in this repo is synthetic.

## What the service does

About 1 in 5 referrals from GPs to specialist clinics comes back because information is missing **[Brief]**. The check finds the gap before the GP sends the referral.

1. The service reads one FHIR R4 Bundle: the draft referral (`ServiceRequest`), the patient and the record (`MedicationStatement`, `Observation`, `Condition`).
2. Code decides which elements the receiving unit needs. The checklist is `src/rules/checklists/cardiology.yaml`.
3. Code masks the personal data. A local model finds text for each element and gives an exact quote. Code keeps a quote only when the quote is in the text.
4. Code merges the text with the record. The record wins for facts: `conflict` and `outdated` come from code only.
5. The service returns one finding per element and writes one audit line with no referral text.

| Status | Meaning |
|---|---|
| `present` | A valid quote shows the element |
| `stated_absent` | The text says that the element is absent, for example "no regular medication" |
| `missing` | The text has no word about the element |
| `unclear` | Implied text, a bad quote or a degraded result |
| `conflict` | The text says absent, but the record has an active item |
| `outdated` | The newest lab in the record is older than 90 days |

- The source of each finding is `rule`, `ehr` or `ai`. A finding with source `ai` is a model finding.
- When the model is down or slow, the service gives the rules-only result with `degraded: true`. It never blocks the send.
- The service does not suggest a diagnosis, a test, an urgency or a treatment. The GP decides.

## Before you start

1. Install `uv` and `make`. Run `make setup` in the repo root.
2. Start Ollama with the model `gemma4:e4b-mlx`.
3. Set the audit key. The service signs each audit line with it, and it does not run without it.

```bash
export AUDIT_HMAC_KEY="$(openssl rand -hex 32)"
```

## Use the CLI

Run one check on one bundle file:

```bash
uv run refgap check data/synthetic/bundle-08.json
```

| Case | Exit code | Output |
|---|---:|---|
| The check ran | 0 | The findings JSON |
| The model is down or slow | 0 | `degraded: true` |
| The bundle is not valid or not found | 2 | `{"error_code": "bad_bundle"}` |
| `AUDIT_HMAC_KEY` is not set | 3 | `audit_key_missing` |

The options are `--checklist`, `--models`, `--audit` and `--user`. Run the command from the repo root, because it reads `models.yaml` from the current folder.

## Use the API

The API is for tests on this computer only. It binds to 127.0.0.1, uses the local model only and has no login. Do not expose it to a network. [src/api/TODO.md](../src/api/TODO.md) lists the security that a deployment needs.

1. Start the server:

   ```bash
   make api
   ```

2. Open Swagger at `127.0.0.1:8000/docs`.
3. Open `POST /v1/check`, select "Try it out" and pick an example: 3 synthetic bundles and 2 corrupted bundles.
4. Send a bundle file from a shell:

   ```bash
   curl -s -X POST 127.0.0.1:8000/v1/check -H 'content-type: application/fhir+json' --data-binary @data/synthetic/bundle-08.json
   ```

| Endpoint | What it does |
|---|---|
| `POST /v1/check` | One check of one FHIR R4 Bundle. The body is the same JSON as the CLI output |
| `GET /health` | Tells that the server runs. It calls no model |
| `GET /docs` | Swagger. `GET /openapi.json` gives the schema |

| Status | Body |
|---:|---|
| 200 | The result. It can have `degraded: true` |
| 413 | `body_too_large`: the body is over 1 MiB |
| 415 | `unsupported_media_type`: use `application/fhir+json` or `application/json`. HL7 v2 text is refused |
| 422 | `bad_bundle` with a `reason`: `not_json`, `not_fhir_bundle`, `not_one_service_request`, `not_one_patient` or `no_authored_on` |
| 500 | `error` |

- Each response has the headers `X-Request-ID` and `Server-Timing: check;dur=<ms>`. Use them to find slow requests in a load test.
- Each request writes one line to `out/audit.jsonl`, with the same `request_id`.
- The local model runs one call at a time. Parallel requests wait, and a request that waits more than 10 s gets the degraded result.
