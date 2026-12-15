---
description: "The guide for users: what the check does, how to run the CLI and the API, and how the kit plugins helped to build it."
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

## Set up the project

Do these steps once. After them, each new terminal in the repo folder loads the variables of `.env`.

1. Install `uv` and `make`. Run `make setup` in the repo root.
2. Start Ollama with the model `gemma4:e4b-mlx`.
3. Copy the example file. Each variable in it has a comment that tells where its value comes from.

   ```bash
   cp .env.example .env
   ```

4. Put a new audit key in `.env`. The service signs each audit line with it, and it does not run without it.

   ```bash
   sed -i '' "s/^AUDIT_HMAC_KEY=.*/AUDIT_HMAC_KEY=$(openssl rand -hex 32)/" .env
   ```

5. If `direnv` is not on your computer, install it and add its hook to `~/.zshrc`. Then open a new terminal.

   ```bash
   brew install direnv
   ```

   ```bash
   echo 'eval "$(direnv hook zsh)"' >> ~/.zshrc
   ```

6. Let `direnv` load the `.envrc` file of the repo. Do this again after each change to `.envrc`.

   ```bash
   direnv allow
   ```

7. Make sure that the key is loaded. The command prints `set`.

   ```bash
   echo ${AUDIT_HMAC_KEY:+set}
   ```

- Do not commit `.env`. It holds your keys, and Git ignores it.
- Keep the audit key fixed. A new key gives new patient hashes, so audit lines of different runs do not match.

## Test it

| Command | What it proves | Needs |
|---|---|---|
| `make check` | Each gate: lints, types, the offline tests with a fake model, the PII scan, the secret scan and the regulation checks | Nothing more |
| `make demo-check` | The 5 demo steps give the expected findings, with a fake model | Nothing more |
| `make test-model` | The check works end to end with the real local model | Ollama |
| `make eval TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score NOTES=evaltask.notes:app_notes RUNS=5` | The labelled cases of `eval/cases.yaml`, 5 runs each, against the rules-only baseline | Ollama |

## Use the CLI

Run one check on one bundle file:

```bash
uv run refgap check data/synthetic/bundle-08.json
```

| Case | Exit code | Output |
|---|---:|---|
| The check ran | 0 | The findings JSON |
| The local model is down or slow | 0 | `degraded: true` |
| The OpenRouter model is down or slow | 0 | The result of the local fallback model. If the local model also fails: `degraded: true` |
| The bundle is not valid or not found | 2 | `{"error_code": "bad_bundle"}` |
| The route or the model is not in `models.yaml` | 2 | `{"error_code": "bad_config"}` |
| No model is given, and the route has no default model | 2 | `{"error_code": "model_missing"}` |
| The route key is empty | 2 | `{"error_code": "key_missing"}` |
| The OpenRouter model has no passing eval on `extract@v2` | 2 | `{"error_code": "model_not_evaluated"}` |
| `AUDIT_HMAC_KEY` or `AUDIT_HMAC_KEY_ID` is not set | 3 | `audit_key_missing` |
| The audit line cannot be written | 4 | `audit_write_failed` on stderr, no result |

The options are `--checklist`, `--models`, `--audit`, `--user`, `--provider` and `--model`. The command finds `models.yaml` in the repo root, so it runs from each folder.

### Pick the model

The local model runs by default. An OpenRouter model runs on request, with the local default model as its fallback. A CLI option wins over its variable.

| Variable | CLI option | Value when empty |
|---|---|---|
| `REFGAP_PROVIDER` | `--provider` | `local` |
| `REFGAP_MODEL` | `--model` | The `default_model` of the route |

The start check stops the start at the first fault, in this order. Each stop gives exit code 2 and an audit line with its code.

1. The route is not in the models file: `bad_config`.
2. No model is given, and the route has no `default_model`: `model_missing`.
3. The model is not in the models file, or it is on another route: `bad_config`.
4. The route has `key_env`, and that key is empty: `key_missing`.
5. A model on a route that is not `ollama` has no passing `eval` record of its own id on the prompt version `extract@v2`: `model_not_evaluated`.

The route `openrouter` has no default model. Thus OpenRouter always needs `REFGAP_MODEL`. An OpenRouter model gets 6 s of the 10 s limit of the model step. After a fault, the local default model answers in the rest of the 10 s.

[guide-models.md](guide-models.md) tells how to pick the model and how the fallback works.

## Environment variables

Set these variables in `.env`. The file `.env.example` lists each one with its source.

| Variable | What it does | Default |
|---|---|---|
| `AUDIT_HMAC_KEY` | The key of the patient hash in the audit line. Required, with 16 characters or more | None: the app does not start |
| `AUDIT_HMAC_KEY_ID` | The ID of the audit key, for example `k-2026-12`. Each audit line holds it in `key_id`. Required, a token | None: the app does not start |
| `REFGAP_PROVIDER` | The route of the run, for example `openrouter`. `--provider` wins over it | `local` |
| `REFGAP_MODEL` | The model of the run, for example `openrouter/gemini-3.8-flash`. `--model` wins over it | The `default_model` of the route |
| `ROUTER_API_KEY` | The OpenRouter key. Required for an OpenRouter model | None |
| `AI_GATEWAY_API_KEY` | The company AI Gateway key. Required only with `models.production.yaml` and `REFGAP_PROVIDER=ai_gateway` | None |
| `REFGAP_LOG_LEVEL` | `debug`, `info`, `warning` or `error` | `info` |
| `REFGAP_TRACE` | `console` prints each trace span to stderr. `otlp` sends each span to the collector | Off |
| `REFGAP_METRICS` | `console` prints the counters and the histograms to stderr when the run ends. `otlp` sends them to the collector | Off |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | The base URL of the OpenTelemetry collector, for example `http://localhost:4318`. Required for the mode `otlp` | None |
| `REFGAP_MODEL_OFF` | `1`, `true`, `on` or `yes` turns the model step off. Each check gives the rules-only result with `result=model_off` | Off |

## Logs, traces and metrics

- **Log:** one JSON line for each event on stderr. The output stays alone on stdout.
- **Content:** a log line holds names, IDs, codes, counts and times. It never holds referral text or record text.
- **Events:** `app_start` (with `provider` and `model`), `model_call`, `check_done` and `audit_write_failed`.
- **One check ID:** the `X-Request-ID` header, the audit line and the `check_done` event share one random ID for each check. The output `request_id` is the ID of the ServiceRequest in the bundle.
- **Traces:** `REFGAP_TRACE=console` prints a `model_step` span for each model call, without the prompt or the answer.
- **Metrics:** `REFGAP_METRICS=console` prints one counter for each event, the time histograms of `model_call` and `check_done`, the token sums `model_call.in_tokens` and `model_call.out_tokens`, and the sum `check_done.n_findings`. The alert rules of `ops/alerts.yaml` read the `check_done` metrics. Each label is a token, such as a model name or a code. Another value stops the start with `bad_metrics_mode`. The API prints the metrics every 60 s and when the process stops.
- **Backend:** the mode `otlp` sends the spans and the metrics over the OpenTelemetry Protocol (OTLP) on HTTP to `OTEL_EXPORTER_OTLP_ENDPOINT`, on the paths `/v1/traces` and `/v1/metrics`. Without the endpoint, the start stops with `bad_trace_mode` or `bad_metrics_mode`. The export holds the same tokens as the console output and no referral text. Add the collector host to the allowlist of the network ([ADR 0016](adr/0016-metrics.md)).

```bash
REFGAP_TRACE=console uv run refgap check data/synthetic/bundle-08.json 2> run.log
```

## Use the API

The API is for tests on this computer only. It binds to 127.0.0.1 and uses the local model only. Each route except `/health` and `/ready` requires an OpenID Connect (OIDC) access token ([ADR 0024](adr/0024-oidc-access-tokens.md)), with `REFGAP_OIDC_ISSUER`, `REFGAP_OIDC_AUDIENCE` and the key file `REFGAP_OIDC_JWKS`. For a local run, `REFGAP_AUTH_MODE=basic` uses basic authentication with `REFGAP_API_USER` and `REFGAP_API_PASSWORD` ([ADR 0015](adr/0015-api-access.md)). Without one of the values, the start stops with exit 2 and `api_auth_missing`. Do not expose the API to a network. [src/api/TODO.md](../src/api/TODO.md) lists the security that a deployment needs.

TLS is optional: set `REFGAP_TLS_CERT` and `REFGAP_TLS_KEY` to the 2 file paths. One path alone stops the start with exit 2 and `bad_tls_config`.

1. Start the server:

   ```bash
   make api
   ```

2. Open Swagger at `127.0.0.1:8000/docs`. The browser asks for the user and the password. `make api` sets `REFGAP_API_DOCS=on`. Without it, `/docs` and `/openapi.json` give 404.
3. Open `POST /v1/check`, select "Try it out" and pick an example: 3 synthetic bundles and 2 corrupted bundles.
4. Send a bundle file from a shell:

   ```bash
   curl -s -u "$REFGAP_API_USER:$REFGAP_API_PASSWORD" -X POST 127.0.0.1:8000/v1/check -H 'content-type: application/fhir+json' --data-binary @data/synthetic/bundle-08.json
   ```

| Endpoint | What it does |
|---|---|
| `POST /v1/check` | One check of one FHIR R4 Bundle. The body is the same JSON as the CLI output |
| `POST /v1/feedback` | One action of the GP on one finding: `{"request_id": "<X-Request-ID>", "element": "ecg", "action": "dismiss"}`. The action is `dismiss`, `send_anyway` or `accept`. It writes one line of tokens only to `out/feedback.jsonl`. Another field or a value that is not a token gives 422 |
| `GET /health` | Tells that the server runs. It calls no model |
| `GET /ready` | 200 with `status: ok` when the start warm-up call passed and the breaker of the model is closed. Else 503 with `model_not_ready`. It calls no model |
| `GET /docs` | Swagger, only with `REFGAP_API_DOCS=on`. It loads only local files. `GET /openapi.json` gives the schema |

| Status | Body |
|---:|---|
| 200 | The result. It can have `degraded: true` |
| 401 | `unauthorized`: the credential is missing or wrong. No check runs and no audit line is written |
| 403 | `no_care_relationship`: the clinician of the token has no care relationship with the patient of the bundle. No model call runs. The audit line has `result=no_care_relationship` |
| 413 | `body_too_large`: the body is over 1 MiB |
| 415 | `unsupported_media_type`: use `application/fhir+json` or `application/json`. HL7 v2 text is refused |
| 422 | `bad_bundle` with a `reason`: `not_json`, `not_fhir_bundle`, `not_one_service_request`, `not_one_patient` or `no_authored_on` |
| 429 | `rate_limited`: the caller sent too many requests. The `Retry-After` header gives the seconds to wait. No check runs and no audit line is written |
| 500 | `error` |
| 503 | `audit_unavailable`: the audit line cannot be written, so the API gives no result. From `/ready` only: `model_not_ready`. From `/v1/feedback` only: `feedback_write_failed` |

- Each response has the headers `X-Request-ID` and `Server-Timing: check;dur=<ms>`. Use them to find slow requests in a load test.
- Each request writes one line to `out/audit-<day>.jsonl`, with the same random `request_id` as the `X-Request-ID` header.
- At the start, the API sends one constant synthetic text to the model through the gateway. This warm-up call loads the model and writes no audit line. Its log event is `warm_up` with `model` and `outcome`. A failed warm-up does not stop the start, but `/ready` gives 503 until a restart.
- The local model runs one call at a time. Parallel requests wait. When the model step of a request passes the hard limit of 10 s, the request gets the degraded result.

## How the kit helped to build it

The project used the plugins of the **agentic-dev-kit** marketplace, commit `708abcc` (kit version 0.4.0, no tag yet): [github.com/odere-pro/agentic-dev-kit](https://github.com/odere-pro/agentic-dev-kit). `.claude/settings.json` turns on 6 plugins: `house-rules`, `reg-check`, `pii-guard`, `eval-kit`, `gateway-guard` and `team-build`.

| Plugin | What it gave | Effect on the work | Evidence |
|---|---|---|---|
| `house-rules` | The hard rules, the STE lint, the test lints, `slice-check` and the reviewer and tester agents | The rules applied from the first card. No stage wrote its own lint or its own review rules | `Makefile` targets `lint-style`, `lint-tests`, `slice-check`; [CONTRIBUTING.md](../CONTRIBUTING.md) |
| `reg-check` | One check per regulation, for 11 declared regulations, and a compliance agent | `make regcheck REG=all` gives 31 PASS rows, 18 answered review rows and 7 SKIP rows, with no FAIL row. A review row names the question that a person must answer | [docs/regulations-result.md](regulations-result.md), [spec/regulations.yaml](../spec/regulations.yaml) |
| `pii-guard` | Hooks and a scan for personal data | The hooks stop personal data before it reaches a log, a commit or the agent. The scan finds 0 PII-shaped strings outside synthetic data | `make pii-scan`, [docs/guardrails.md](guardrails.md) |
| `gateway-guard` | A hook that stops a model call outside `src/gateway` | One model door without a review of each import. The AI inventory finds 0 call sites outside the gateway | `make ai-inventory`, [docs/guardrails.md](guardrails.md) |
| `eval-kit` | The eval runner, the label check and the frozen test split | One command runs the labelled cases 5 times against a rules-only baseline | `make eval`, [eval/RESULTS.md](../eval/RESULTS.md) |
| `team-build` | Role agents and a task-file runner | Planned cards for each role. The stage sessions did not have the role agents | None |

**Developer experience (DX).**

- One command, `make check`, runs each gate before each commit.
- A gate fails with a file, a line and a rule ID, not with a vague message.
- A hook stops a mistake at the moment it happens, for example a read of `.env` or a call outside the gateway.
- The rules live in plugins, so a new repo gets the same rules from one line in `.claude/settings.json`.

**Limits.** Nobody measured a build without the kit, so the time that the kit saved is not a number. No pull request had a review by a person ([docs/guardrails.md](guardrails.md)). The kit checks the rules, but it does not take the place of that review.
