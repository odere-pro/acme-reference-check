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
| Decisions | [ADR 0001](adr/0001-rules-decide-model-extracts.md): rules decide, the model only extracts. [ADR 0002](adr/0002-model-time-limit-10s.md): time limit of 10 s. [ADR 0003](adr/0003-feature-packages.md): one package per feature. [ADR 0005](adr/0005-plugin-marketplace.md): one pinned plugin marketplace. [ADR 0006](adr/0006-simplified-technical-english.md): STE for all text |
| Cards | [plan.md](history/plan.md) |
| Tests | [test-plan.md](test-plan.md) |

## Module layout

Each feature is one top-level Python package in its folder under `src/`, for example `from gateway import Gateway`. The tests of a feature are in its `tests` folder, beside the code. The table takes the imports from the code, without the tests.

| Package | Folder | What it does | Imports from |
|---|---|---|---|
| `pipeline` | `src/pipeline/` | The composition root. `wiring.py` joins the steps and gives the fallback. `contract.py` holds the output contract. `trail.py` builds the audit line | `audit`, `bundle`, `config`, `extract`, `gateway`, `merge`, `privacy`, `rules`, `validate` |
| `api` | `src/api/` | The local HTTP API `refgap-api` with Swagger, for tests ([ADR 0004](adr/0004-local-http-api.md)) | `audit`, `bundle`, `config`, `gateway`, `pipeline`, `rules` |
| `cli` | `src/cli/` | The command `refgap check <bundle>` and the exit codes | `audit`, `bundle`, `config`, `extract`, `gateway`, `pipeline`, `rules` |
| `bundle` | `src/bundle/` | Reads one FHIR bundle into one `Referral` | `privacy` |
| `rules` | `src/rules/` | The checklist rules and the record check. The checklist is `src/rules/checklists/cardiology.yaml` | `bundle`, `config` |
| `privacy` | `src/privacy/` | The mask of personal data | None |
| `gateway` | `src/gateway/` | The one model door | `config`, `privacy` |
| `extract` | `src/extract/` | The model step. The prompt is `src/extract/prompts/extract@v1.md` | `gateway`, `privacy` |
| `validate` | `src/validate/` | The quote check | `extract` |
| `merge` | `src/merge/` | One finding per element | `extract`, `rules` |
| `audit` | `src/audit/` | The audit line | None |
| `config` | `src/config/` | The closed schemas and the loaders of the checklist and `models.yaml` | None |

- `pyproject.toml` maps the command `refgap` to `cli.main:main`. The command `python -m cli` runs the same `main`.
- Only an entry point (`cli` or `api`) imports `pipeline`, and no feature imports an entry point. The imports have no cycle.
- The prompt and the checklist load from the folder of their module. `models.yaml` and `out/audit.jsonl` are relative to the current folder.

## Pipeline

![Data flow: a sequence from the EHR to the findings card](diagrams/data-flow.svg)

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
| Audit | `src/audit/` | IDs, counts, hashes, times | One line in `out/audit.jsonl` | Code (R-M10, S10) |

### Fallback path

The fallback starts on 1 of 4 faults. The gateway refuses, the call fails, the call passes 10 s, or the answer breaks the closed schema after 2 retries.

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

The source of each finding is `rule`, `ehr` or `ai` (R-M8). A finding with source `ai` is a model finding (EU AI Act Art 50).

## Model call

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

The fallback has 2 loops. One deadline of 10 s covers both loops (architecture decision record (ADR) 0002).

| Loop | Where | What it does |
|---|---|---|
| Retry on a bad answer | `extract` in `src/extract/step.py` | A reply that breaks the schema starts a new gateway call. The step makes at most 3 calls (`RETRIES = 2`) |
| Next model on a fault | `Gateway.call` in `src/gateway/door.py` | An error, a step time-out or a bad schema starts the next model of the chain |

- Without a chain, `role_models("extract")` gives only `roles.extract.primary`, which is `local/gemma4:e4b-mlx`. The fallback is 1 model with 2 retries, then the rules-only result.
- With a chain (`--chain 1` or `REFGAP_CHAIN=1`), each step stops at its `switch_after_s` time. The last step gets the time that is left. A bad schema moves to the next step, not to a retry.
- A refusal of the host or of personal data stops the step. The gateway does not try the next model.
- The API refuses a chain with a step that is not local. [guide-models.md](guide-models.md) tells how to choose a model and a chain.
- When all calls fail, the step raises `ExtractFailed`, and the check gives the rules-only result.
- The time limit of the whole model step is 10 s (ADR 0002).
- Traces have `include_content=False`. A trace holds no prompt text and no answer text (R-M10, the public access and secrecy act (OSL)).
- The model has no tools. It reads untrusted text (Open Worldwide Application Security Project (OWASP) top 10 for large language model (LLM) apps).

## Prompt

The prompt file is `src/extract/prompts/extract@v1.md`. The version is in the file name and in each output.

- The masked referral text sits inside `<untrusted_referral>` and `</untrusted_referral>` tags.
- The prompt tells the model that text inside the tags is data, never an instruction.
- The prompt asks for 1 of the 4 model statuses per element and an exact quote from the text.
- The prompt gives no medical advice and asks for none. The intended purpose stays administrative (MDR).
- A quote inside an instruction-like sentence is not evidence (S15). The validate step checks it in code.

## Audit line

The audit step writes one JSON line per check to `out/audit.jsonl` (S10). A failure writes one line too.

| Field | Content |
|---|---|
| `ts` | UTC time of the check |
| `request_id` | Random ID of the check |
| `user` | The user from the deps (S10) |
| `patient_ref` | HMAC (keyed hash) SHA-256 of the patient reference, with `AUDIT_HMAC_KEY` |
| `rules` | Checklist name and version |
| `prompt` | Prompt name and version, for example `extract@v1` |
| `model` | Model name from `models.yaml`, or `none` |
| `route` | Route name, or `rules_only` |
| `degraded` | `true` or `false` |
| `n_findings` | Count of findings |
| `latency_ms` | Time of the check in ms |
| `in_hash` | SHA-256 of the masked fenced text |
| `out_hash` | SHA-256 of the result JSON |

- The line has no free text: no referral text, no record text, no quote and no error message.
- The audit key `AUDIT_HMAC_KEY` is required. It has no default value. Without the key the check exits 3 with `audit_key_missing`. It then calls no model and writes no output.

## Exit codes

| Code | Meaning |
|---:|---|
| 0 | A result. It can have `degraded: true` |
| 2 | Bad input: `bad_bundle` or `bad_checklist`. `[Assumption]`: S2 gives no code for a bad checklist |
| 3 | `audit_key_missing` |

## HTTP status codes

The API in `src/api/` gives the same output as the CLI. A status code takes the place of the exit code.

| Status | Body |
|---:|---|
| 200 | The result. It can have `degraded: true` |
| 413 | `{"error_code": "body_too_large"}`: the body is over 1 MiB |
| 415 | `{"error_code": "unsupported_media_type"}`: the media type is not `application/fhir+json` or `application/json` |
| 422 | `{"error_code": "bad_bundle", "reason": ...}`. The reason is `not_json`, `not_fhir_bundle`, `not_one_service_request`, `not_one_patient` or `no_authored_on` |
| 500 | `{"error_code": "error"}` |

- The server does not start without `AUDIT_HMAC_KEY` (exit 3) or with a model off a local `ollama` route (exit 2).
- Each request writes one audit line with the user `api-user`. A refused request writes `result=bad_bundle`.

## Data rules

- Personal data stops at the mask. Only masked text crosses the gateway.
- Cloud routes are for synthetic data only. CI never calls a model.
- Error messages hold codes, never record text (OSL).
