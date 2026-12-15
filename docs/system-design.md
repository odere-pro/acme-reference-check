---
description: "The pipeline design: the feature packages and their imports, the work of the code and the model, and the data between the steps."
tags: [design, pipeline]
timestamp: 2026-12-08T15:31:44Z
---

# System design

**Bottom line:** the check is a pipeline of small steps in code. Code reads the bundle, runs the rules and the record check, and masks the text. The model only extracts a status and a quote through the one gateway. Code validates each quote, merges the results and writes one audit line. When the model fails or is slow, the check gives a rules-only result with `degraded: true`.

| Field | Value |
|---|---|
| Input | `spec/02-compiled-spec.md`, `spec/02-decisions.md`, `spec/03-regulations.md`, `spec/04-models.md`, `AGENTS.md` |
| Decisions | [ADR 0001](adr/0001-rules-decide-model-extracts.md): rules decide, the model only extracts. [ADR 0002](adr/0002-model-time-limit-10s.md): hard limit of 10 s for the model step, target of 2 s. [ADR 0007](adr/0007-model-choice-and-local-fallback.md): model choice and local fallback. [ADR 0003](adr/0003-feature-packages.md): one package per feature. [ADR 0005](adr/0005-plugin-marketplace.md): one pinned plugin marketplace. [ADR 0006](adr/0006-simplified-technical-english.md): STE for all text. [ADR 0008](adr/0008-ports-and-fakes.md): ports and fakes. [ADR 0012](adr/0012-masked-text-type.md): a masked text type. [ADR 0011](adr/0011-configuration.md): configuration at the boundary. [ADR 0009](adr/0009-one-use-case-service.md): one use-case service. [ADR 0010](adr/0010-error-codes-and-end-states.md): error codes and end states. [ADR 0014](adr/0014-resilience-policy.md): retry, backoff and a circuit breaker. [ADR 0015](adr/0015-api-access.md): API access. [ADR 0016](adr/0016-metrics.md): metrics. [ADR 0013](adr/0013-operations-layer.md): the operations layer. [ADR 0017](adr/0017-audit-fail-closed.md): no result without an audit line. [ADR 0021](adr/0021-daily-audit-file.md): one audit file for each day. [ADR 0018](adr/0018-eval-bound-to-model-build.md): the eval record holds the model build. [ADR 0019](adr/0019-production-route-in-the-api.md): the production route in the API. [ADR 0020](adr/0020-audit-key-id.md): a key ID in the audit line. [ADR 0022](adr/0022-throttle-after-the-credential-check.md): the throttle acts only on wrong credentials. [ADR 0023](adr/0023-checker-talk-gives-missing.md): a quote refused as checker talk gives `missing`. [ADR 0024](adr/0024-oidc-access-tokens.md): OIDC access tokens. Proposed: [ADR 0025](adr/0025-astro-site-and-design-system.md): an Astro site, a design system package and a strict CSP. Proposed: [ADR 0026](adr/0026-design-system-workbench.md): a design system workbench in the package. |
| Tests | [test-plan.md](test-plan.md) |
| Patterns | [patterns.md](patterns.md): the code, the decision record and the gate of each pattern, with the diagrams of the model call, the retry and the breaker |

## Module layout

![Module layout: the entry points, the composition root, the boundary, the core and the operations layer](diagrams/module-layout.svg)

Each feature is one top-level Python package in its folder under `src/`, for example `from gateway import Gateway`. The tests of a feature are in its `tests` folder, beside the code. The table takes the imports from the code, without the tests.

| Package | Folder | What it does | Imports from |
|---|---|---|---|
| `pipeline` | `src/pipeline/` | The composition root. `wiring.py` joins the steps, runs the retry and the fallback chain, and holds the classify table. `contract.py` holds the output contract. `trail.py` builds the audit line. `meters.py` holds the metrics table. `service.py` is the one flow of a check for `cli` and `api` | `audit`, `bundle`, `config`, `extract`, `gateway`, `kernel`, `merge`, `observe`, `privacy`, `resilience`, `rules`, `validate` |
| `api` | `src/api/` | The local HTTP API `refgap-api` with Swagger, for tests ([ADR 0004](adr/0004-local-http-api.md)). An OIDC access token ([ADR 0024](adr/0024-oidc-access-tokens.md)), basic authentication for local runs and an optional TLS pair ([ADR 0015](adr/0015-api-access.md)) | `audit`, `bundle`, `config`, `gateway`, `kernel`, `observe`, `pipeline.service`, `resilience`, `rules`, `secure` |
| `cli` | `src/cli/` | The command `refgap check <bundle>` and the exit codes | `audit`, `bundle`, `config`, `gateway`, `kernel`, `observe`, `pipeline.service`, `resilience`, `rules` |
| `bundle` | `src/bundle/` | Reads one FHIR bundle into one `Referral` | `kernel`, `privacy` |
| `rules` | `src/rules/` | The checklist rules and the record check. The checklist is `src/rules/checklists/cardiology.yaml` | `bundle`, `config` |
| `kernel` | `src/kernel/` | The clock port, its real adapter and its fake, the codes, the fault groups and the end states ([ADR 0008](adr/0008-ports-and-fakes.md), [ADR 0010](adr/0010-error-codes-and-end-states.md)) | None |
| `privacy` | `src/privacy/` | The mask of personal data | None |
| `gateway` | `src/gateway/` | The one model door | `config`, `kernel`, `observe`, `privacy`, `resilience`, `secure` |
| `extract` | `src/extract/` | The model step: one call and one parse through the port `ModelDoor`. The prompt is `src/extract/prompts/extract@v2.md` | `kernel`, `privacy` |
| `validate` | `src/validate/` | The quote check | `extract` |
| `merge` | `src/merge/` | One finding per element | `extract`, `rules` |
| `audit` | `src/audit/` | The audit line | `kernel` |
| `config` | `src/config/` | The settings, the closed schemas and the loaders of the checklist and `models.yaml`. It builds the policies of `resilience` from the `resilience:` part of `models.yaml` | `extract`, `kernel`, `resilience`, `rules` |
| `observe` | `src/observe/` | The operations layer: the log events, the traces, the metrics and `model_step` | None |
| `secure` | `src/secure/` | The operations layer: the host and route checks, the body limits, basic authentication and the TLS pair | None |
| `resilience` | `src/resilience/` | The operations layer: the time limit, the retry with backoff, the fallback loop and the circuit breaker | None |

- `pyproject.toml` maps the command `refgap` to `cli.main:main`. The command `python -m cli` runs the same `main`.
- Only an entry point (`cli` or `api`) imports `pipeline`, and no feature imports an entry point. The imports have no cycle.
- The prompt and the checklist load from the folder of their module. `models.yaml` and the `out/` folder of the audit files are relative to the current folder.

### Operations layer

Architecture decision record (ADR) [0013](adr/0013-operations-layer.md) gives the operations layer. It holds all operational logic in 3 self-contained modules. The table gives the current state.

| Module | Holds | Attached by | Decision |
|---|---|---|---|
| `observe` | `event` and the JSON log, `setup_tracing`, the metrics (`MetricRow`, `setup_metrics`, `stop_metrics`) and `model_step`: the span, the timer and the `model_call` event of one model call | `gateway` (`model_step`), `pipeline` (events and the metrics table), `cli` and `api` (the start of the log, the traces and the metrics) | [ADR 0016](adr/0016-metrics.md) |
| `secure` | `allowed_host`, `has_local_route`, `has_gateway_route`, `media_type_ok`, `size_ok`, `BasicAuth`, `BearerAuth`, the middlewares `BasicAuthMiddleware` and `BearerMiddleware`, and `TlsConfig` | `gateway` (`allowed_host`), `api` (the route check, the body limits, the access token, basic authentication and TLS) | [ADR 0015](adr/0015-api-access.md), [ADR 0024](adr/0024-oidc-access-tokens.md) |
| `resilience` | `call_with_limit`, `retry` with `RetryPolicy` and `backoff`, the minimum try time `min_try_s`, `Breakers` with `BreakerPolicy`, and the fallback helper `first_good` | `gateway` (`call_with_limit`), `config` (the policies), `pipeline` (the retry, the breakers and the fallback chain), `api` (one breaker set for all checks), `cli` (the system clock) | [ADR 0014](adr/0014-resilience-policy.md) |

- The 3 modules import only the standard library and their own third-party library. `observe` imports `opentelemetry`. They import no package of this app, also not `kernel`.
- Each module has its own `config.py` with `from_mapping` and its own `codes.py`. `resilience` also has `ports.py` with its `Clock` and `fakes.py` with `FakeClock`.
- The core does not import the 3 modules. Only `gateway`, `config`, `pipeline`, `cli` and `api` use them. `config` only builds the policies.
- `Gateway.call` runs `observe.model_step` around each step. Inside it, the steps are in this order: the check for personal data, the client, the host check and `resilience.call_with_limit`. The host check compares the host with the route and runs `secure.allowed_host`.
- Each retry and each sleep stay inside the one limit of 10 s ([ADR 0002](adr/0002-model-time-limit-10s.md)).
- Only `resilience` imports `threading`. A test in `test_architecture.py` checks it ([ADR 0014](adr/0014-resilience-policy.md)).
- A different project can copy one module folder. The "Reuse in another project" part of the `AGENTS.md` of each module gives the steps.

#### The sidecar and the kernel

- **Why in the process:** ADR 0013 puts the sidecar in the app process. A sidecar process adds a process, a network call and a deployment. A later move to a sidecar process replaces a wrapper in `gateway` and `pipeline`, and changes no code of the core.
- **No import in each direction:** `observe`, `secure` and `resilience` do not import `kernel`, and `kernel` does not import them.
- **Codes:** each module has its own `codes.py`. `src/pipeline/tests/test_operations.py` proves that each code is a member of `kernel.Code`.
- **Clock:** `resilience` has its own `Clock` protocol. The protocol is structural, so `kernel.SYSTEM_CLOCK` and `kernel.fakes.FixedClock` match it with no import. The same test file proves it.
- **Glue:** `config` makes the policies from `models.yaml`. `pipeline/wiring.py` maps each `kernel.Code` fault to the retry (`RETRY_TABLE`) and to the breaker (`BREAKER_FAULTS`).

## Pipeline

![Data flow: a sequence from the electronic health record (EHR) to the findings card](diagrams/data-flow.svg)

![AI unavailable: the check gives the rules-only result](diagrams/ai-unavailable.svg)

| Step | Folder | Input | Output | Decides |
|---|---|---|---|---|
| Adapter | `src/bundle/` | Bundle JSON | One `Referral` | Code. A bad bundle gives `bad_bundle` (R-M1) |
| Checklist | `src/rules/` | `src/rules/checklists/cardiology.yaml` | The elements, in checklist order | Code. An unknown field fails (R-M2, S2, S16) |
| Record check | `src/rules/` | `Referral` record parts | Active medicines, newest lab per element and its age | Code. Older than 90 days gives `outdated` (R-M3, S3) |
| Mask | `src/privacy/` | Referral text | Masked text with placeholders | Code (R-M4) |
| Gateway | `src/gateway/` | Masked text | One model call or a refusal | Code. Unmasked text and hosts off the allowlist are refused (R-M4, S4) |
| Extract | `src/extract/` | Masked text inside `<untrusted_referral>` tags | Per element: status and quote | The model finds text only (R-M5) |
| Validate | `src/validate/` | Model answer and the sent text | Kept quotes. A bad quote gives `unclear` with evidence `null` | Code (R-M6, S6, S15) |
| Merge | `src/merge/` | Rules, record and validated model results | One finding per element | Code. The record wins for facts: `conflict` and `outdated` (R-M7, S7) |
| Output | `src/cli/` | Findings | JSON on stdout | Code (R-M8, S18) |
| Audit | `src/audit/` | IDs, counts, hashes, times | One line in `out/audit-<day>.jsonl` | Code (R-M10, S10) |

### Fallback path

The rules-only result starts on 1 of 5 faults:

- The gateway refuses the call.
- The call fails after its retries.
- The model step passes its limit of 10 s.
- The answer breaks the closed schema after 2 retries.
- The circuit breaker of the model is open.

For an OpenRouter model, the local default model answers first, before the rules-only result. See [Model fallback](#model-fallback).

- The check keeps the rule and record findings. Each text-only element gets `unclear` with source `rule` (S9).
- The output has `degraded: true`. The exit code is 0. The check never blocks the send (R-M9).
- A refusal of unmasked text writes audit `result=pii_refused` (S4).
- The audit line has `route=rules_only` and `degraded: true`.

## Statuses and sources

| Status | Who sets it | When |
|---|---|---|
| `present` | Model, then code keeps it | A valid quote shows the element |
| `stated_absent` | Model, then code keeps it | A valid quote says the element is absent, for example "no regular meds" |
| `missing` | Model or code | The text has no word about the element |
| `unclear` | Model or code | Implied text, a bad quote, a skipped element or a degraded result |
| `conflict` | Code only | The text says `stated_absent` and the record has 1 or more matching active items (S7) |
| `outdated` | Code only | The newest record lab for the element is older than `max_lab_age` (S7) |

The source of each finding is `rule`, `ehr` or `ai` (R-M8). A finding with source `ai` is a model finding (European Union (EU) AI Act Art 50).

## Model call

![Model call: the patterns on the path of one check](diagrams/model-call.svg)

The extract step calls `Gateway.call` in `src/gateway/door.py`. The gateway calls the model through `AgentClient` in `src/gateway/clients.py`, which wraps a PydanticAI `Agent`:

```python
Agent(
    OpenAIChatModel(entry.id, provider=_provider(route, env)),
    output_type=str,
    model_settings={**entry.settings, "temperature": 0},
    capabilities=[Instrumentation(InstrumentationSettings(include_content=False))],
)
```

- The model returns text. `parse` in `src/extract/step.py` checks the text against the closed schema `Answer`. Code drops an element that is not on the checklist (S5).
- `Answer` holds one item per checklist element with `element`, `status` and `quote`.
- The settings of each model come from `models.yaml`, for example `openai_reasoning_effort: none`. The code names no model.

### Model fallback

The local model runs by default. An OpenRouter model runs on request, and the local default model is its fallback. A local run has no fallback model. The model step has a hard limit of 10 s, retries and fallback included. The target for a warm check is 2 s at the 95th percentile (p95) (architecture decision record (ADR) 0002, ADR 0007).

| Part | Where | What it does |
|---|---|---|
| Model choice | `select_model` in `src/config/loader.py`, called by `preflight` in `src/pipeline/wiring.py` | Picks the model from `REFGAP_PROVIDER` and `REFGAP_MODEL`, or from `--provider` and `--model`. Stops the start with `bad_config`, `model_missing` or `key_missing` |
| Eval gate | `require_eval` in `src/config/loader.py`, called by `preflight` | Stops the start with `model_not_evaluated` when a model on a route that is not `ollama` has no `eval` record with `result: pass` on `extract@v2` and its own model id |
| Fallback model | `attempts` and `fallback_model` in `src/config/loader.py`, run by `_extract` in `src/pipeline/wiring.py` | Gives the local default model for a model on another route. Gives no model for a local model |
| Time split | `attempts` and `REMOTE_SHARE` in `src/config/loader.py` | Gives the OpenRouter model 6 s (60 % of 10 s). Gives the local fallback model the rest of the 10 s |
| Retry | `_attempt` and `RETRY_TABLE` in `src/pipeline/wiring.py`, with `resilience.retry` | A bad schema retries at once. A model error retries with backoff. A time-out, an open breaker and a refusal stop the retry. The `retry` part of `models.yaml` gives at most 3 tries for each model |
| Circuit breaker | `Breakers` in `src/resilience/breaker.py`, called by `_attempt` | 3 faults (`time_out` or `model_error`) open the breaker of a model for 30 s. An open breaker gives `circuit_open`, and the chain goes to the fallback. The API keeps one breaker set for all checks |
| Thread cap | `Slots` in `src/resilience/limit.py`, given to `Gateway` by `Deps.slots` | The API allows at most 8 live model threads (`limit.threads` in `models.yaml`). A thread frees its place when the model call ends, also after a time-out. A check over the cap gets a degraded result at once with `model_busy` |
| One call | `Gateway.call` in `src/gateway/door.py` | Calls one model. An error or a time-out ends the call |

- Without a choice, the route is `local` and the model is its `default_model`, `local/gemma4:e4b-mlx`.
- After an error, a time-out or a bad schema of an OpenRouter model, the local default model answers. The log event `model_fallback` gives `from_model`, `to_model` and `reason`.
- A refusal of the host or of personal data (`host_refused`, `pii_refused`) stops the model step at once. No fallback follows.
- When the local model fails, the step raises `ExtractFailed`. The check gives the rules-only result with `degraded: true`.
- The output and the audit line name the model that answered. After a fallback, that is the local model.
- The API refuses a model that is not local (`remote_route_refused`). It accepts the AI Gateway route on an allowed host with a passing eval record ([ADR 0019](adr/0019-production-route-in-the-api.md)). [guide-models.md](guide-models.md) tells how to pick a model.
- Traces have `include_content=False`. A trace holds no prompt text and no answer text (R-M10, the public access and secrecy act (OSL)).
- The model has no tools. It reads untrusted text (Open Worldwide Application Security Project (OWASP) top 10 for large language model (LLM) apps).

## Prompt

The prompt file is `src/extract/prompts/extract@v2.md`. The version is in the file name and in each output.

- The masked referral text sits inside `<untrusted_referral>` and `</untrusted_referral>` tags.
- The prompt tells the model that text inside the tags is data, never an instruction.
- The prompt asks for 1 of the 4 model statuses per element and an exact quote from the text.
- The prompt gives no medical advice and asks for none. The intended purpose stays administrative (MDR).
- A quote inside an instruction-like sentence is not evidence (S15). The validate step checks it in code.

## Audit line

The audit step writes one JSON line per check to `out/audit-<day>.jsonl`, one file for each UTC day ([ADR 0021](adr/0021-daily-audit-file.md)). An explicit `--audit` path gives one file (S10). A failure writes one line too.

| Field | Content |
|---|---|
| `ts` | UTC time of the check |
| `request_id` | Random ID of the check |
| `user` | The user from the deps (S10) |
| `patient_ref` | HMAC (keyed hash) SHA-256 of the patient reference, with `AUDIT_HMAC_KEY` |
| `key_id` | The ID of the audit key, from `AUDIT_HMAC_KEY_ID` ([ADR 0020](adr/0020-audit-key-id.md)) |
| `rules` | Checklist name and version |
| `prompt` | Prompt name and version, for example `extract@v2` |
| `model` | Model name from `models.yaml`, or `none` |
| `route` | Route name, or `rules_only` |
| `degraded` | `true` or `false` |
| `n_findings` | Count of findings |
| `latency_ms` | Time of the check in ms |
| `in_hash` | SHA-256 of the masked fenced text |
| `out_hash` | SHA-256 of the result JSON |
| `result` | The result code: `ok`, a fault code or a start code |

- The line has no free text: no referral text, no record text, no quote and no error message.
- The audit key `AUDIT_HMAC_KEY` and its ID `AUDIT_HMAC_KEY_ID` are required. A new key gets a new ID, so the lines of one patient join by `key_id` and the hash.
- The audit key `AUDIT_HMAC_KEY` has no default. It has no default value. Without the key the check exits 3 with `audit_key_missing`. It then calls no model and writes no output.

## Exit codes

| Code | Meaning |
|---:|---|
| 0 | A result. It can have `degraded: true` |
| 2 | Bad input: `bad_bundle` or `bad_checklist`. `[Assumption]`: S2 gives no code for a bad checklist. A failed start check: `bad_config`, `model_missing`, `key_missing`, `model_not_evaluated`, `bad_log_level`, `bad_trace_mode` or `bad_metrics_mode`. For the API also `remote_route_refused`, `api_auth_missing` or `bad_tls_config` |
| 3 | `audit_key_missing` |
| 4 | `audit_write_failed`: the audit line cannot be written, so the check gives no result ([ADR 0017](adr/0017-audit-fail-closed.md)) |

## HTTP status codes

The API in `src/api/` gives the same output as the CLI. A status code takes the place of the exit code.

| Status | Body |
|---:|---|
| 200 | The result. It can have `degraded: true` |
| 401 | `{"error_code": "unauthorized"}`: the access token or the basic authentication credential is missing or wrong |
| 403 | `{"error_code": "no_care_relationship"}`: the clinician of the token has no care relationship with the patient |
| 413 | `{"error_code": "body_too_large"}`: the body is over 1 MiB |
| 415 | `{"error_code": "unsupported_media_type"}`: the media type is not `application/fhir+json` or `application/json` |
| 422 | `{"error_code": "bad_bundle", "reason": ...}`. The reason is `not_json`, `not_fhir_bundle`, `not_one_service_request`, `not_one_patient` or `no_authored_on` |
| 429 | `{"error_code": "rate_limited"}`: the caller sent too many requests. The `Retry-After` header gives the seconds to wait |
| 500 | `{"error_code": "error"}` |
| 503 | `{"error_code": "audit_unavailable"}`: the audit line cannot be written, so the API gives no result ([ADR 0017](adr/0017-audit-fail-closed.md)) |

- The API does not start without `AUDIT_HMAC_KEY` (exit 3) or with a model off a local `ollama` route (exit 2).
- The API does not start without `REFGAP_API_USER` or `REFGAP_API_PASSWORD` (exit 2, `api_auth_missing`).
- The API does not start with only one of `REFGAP_TLS_CERT` and `REFGAP_TLS_KEY`, or with a TLS file that it cannot read (exit 2, `bad_tls_config`).
- A caller over the rate limit of `src/api/server.yaml` gets 429. It writes one `rate_limited` log event and one counter, and no audit line.
- `/docs` and `/openapi.json` are off. `REFGAP_API_DOCS=on` turns them on, and Swagger then loads only the local files of `src/api/swagger/`.
- Each response has `X-Content-Type-Options`, `X-Frame-Options`, `Content-Security-Policy`, `Referrer-Policy` and `Cache-Control: no-store`. The API has no cross-origin resource sharing (CORS) middleware, so a browser on another origin cannot read a response.
- A refused request writes one `unauthorized` log event and one counter, and no audit line. `/health` and `/ready` need no credential.
- Each request writes one audit line. The user is the `sub` of the access token, or `api-user` with basic authentication. A refused body writes its own result: `unsupported_media_type` for a 415, `body_too_large` for a 413 and `bad_bundle` for a 422. A patient with no care relationship writes `no_care_relationship`.

## Data rules

- Personal data stops at the mask. Only masked text crosses the gateway.
- Cloud routes are for synthetic data only. CI never calls a model.
- Error messages hold codes, never record text (OSL).
