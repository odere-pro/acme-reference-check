---
description: "The pipeline of small steps, the mask before the gateway, and the rules-only result when the model fails."
tags: [architecture, pipeline]
timestamp: 2026-12-08T21:06:42Z
---

# Architecture

**Bottom line:** the check is a pipeline of small steps in code. Personal data stops at the mask, and only masked text goes through the one gateway to the model. When an OpenRouter model fails, the local model answers. When the local model fails or is slow, the check gives a rules-only result and never blocks the send.

The target for a warm check is 2 s at the 95th percentile (p95), and the model step has a hard limit of 10 s. The measured p95 of the warm local model call is the `p95_latency_s` row of [eval/RESULTS.md](../eval/RESULTS.md). The cost per call is 0 dollars (USD) on the local model. `uv run python eval/cost.py` gives the token counts of the last eval. Availability is not measured.

| Field | Value |
|---|---|
| Part | Part 3 of the presentation, about 7 min |
| Input | [system-design.md](system-design.md), [eval/RESULTS.md](../eval/RESULTS.md), `eval/calls.jsonl`, `models.yaml`, the code in `src/` |
| Decision | [ADR 0001](adr/0001-rules-decide-model-extracts.md): rules decide, the model only extracts. [ADR 0002](adr/0002-model-time-limit-10s.md): hard limit of 10 s for the model step, target of 2 s. [ADR 0007](adr/0007-model-choice-and-local-fallback.md): model choice and local fallback |
| Regulations | [regulations-result.md](regulations-result.md) |
| Lint | `uv run python scripts/spec_lint.py --sources docs/architecture.md` |

## Target product

The target product is a check service that the EHR calls when the GP signs a draft referral. The service reads the record with the token of the GP. Only masked text leaves the service, and only through the AI Gateway. Each part with the tag `[Assumption]` needs a decision by Acme.

![Target product: the EHR, the check service, the mask and the AI Gateway](diagrams/target-architecture.svg)

| Component | Job | Built in this prototype |
|---|---|---|
| Sign hook | The EHR calls the service when the GP signs the draft. The GP can always send | No. The CLI reads a file |
| Check service | Reads the record, runs the rules, the mask, the model step and the merge | Yes, as the CLI `refgap check` |
| FHIR reads | Reads 6 resource types with the token of the GP. No standing read of all patients | No. The adapter reads a synthetic bundle |
| Mask | Replaces name, personnummer, phone and address before the gateway | Yes, `src/privacy/mask.py` |
| AI Gateway | The only exit to a model. It checks the host, the key and the retention | Partly. `src/gateway/door.py` is the one door. `models.production.yaml` names the AI Gateway route |
| Findings card | Shows each gap with its evidence next to the draft. It never blocks the send | No. The CLI prints JSON |

### Latency budget

The budget sums to 1.98 s, under the target of 2 s. Each value is an estimate, except the model step.

| Step | Budget (s) | Basis |
|---|---:|---|
| Sign hook to the service | 0.05 | `[Estimate]` one call in the same network |
| FHIR reads, 6 resource types in parallel | 0.30 | `[Estimate]` |
| Rules, record check and mask | 0.02 | `[Estimate]` code only, no network |
| AI Gateway and model call | 1.50 | The measured p95 of the warm local model is `p95_latency_s` in `eval/RESULTS.md`. The gateway hop adds `[Estimate]` |
| Quote check and merge | 0.01 | `[Estimate]` code only |
| Findings card to the EHR | 0.10 | `[Estimate]` |
| **Sum** | **1.98** | Target 2 s or less |

The model step decides the budget. The local model on a laptop is over the budget of the step (the `p95_latency_s` row of [eval/RESULTS.md](../eval/RESULTS.md)). Thus the target product needs a model server or a hosted route with a measured p95 of 1.5 s or less.

## Diagram

The first diagram is the normal path. The second diagram is the rules-only path. Before that path, an OpenRouter model falls back to the local model ([ADR 0007](adr/0007-model-choice-and-local-fallback.md)). The code that joins the steps and gives the fallback is in `src/pipeline/wiring.py`.

![Data flow: a sequence from the EHR to the findings card](diagrams/data-flow.svg)

![AI unavailable: the check gives the rules-only result](diagrams/ai-unavailable.svg)

### Inside the check service

The module layout shows the features and the operations layer. The model call shows the patterns on the path of one check. The retry timeline and the circuit breaker show the resilience policy ([ADR 0014](adr/0014-resilience-policy.md)). The table "Patterns on the diagrams" in [patterns.md](patterns.md) gives the label of each pattern on each diagram.

![Module layout: the entry points, the composition root, the boundary, the core and the operations layer](diagrams/module-layout.svg)

![Model call: the patterns on the path of one check](diagrams/model-call.svg)

![Retry with backoff inside the 10 s limit](diagrams/retry-timeline.svg)

![Circuit breaker: the 3 states of one model](diagrams/circuit-breaker.svg)

## Data flow

| Line | Data that crosses the line | Data that never crosses the line | Code |
|---|---|---|---|
| EHR to adapter | The FHIR bundle: referral text, patient, observations, medicines, conditions | Nothing is stored. The adapter reads one bundle per check | `src/bundle/adapter.py` |
| Adapter to rules and record check | The record parts and the checklist elements | The record does not go to the model | `src/rules/` |
| Mask to gateway | The referral text with placeholders for name, personnummer, phone and address | The 4 kinds of personal data. The gateway refuses text that still has them | `src/privacy/mask.py`, `src/gateway/door.py` |
| Gateway to model | The masked text inside `<untrusted_referral>` tags and the prompt `extract@v2` | The record, the identity and the audit key. Hosts off the allowlist are refused | `src/gateway/door.py` |
| Model to validate | Per element: a status and a quote | The model gets no tools. Code keeps a quote only when it is in the sent text | `src/validate/quotes.py` |
| Merge to output | One finding per element: status, evidence, source, versions, `degraded` | No advice on diagnosis, tests, urgency or treatment | `src/merge/findings.py`, `src/pipeline/contract.py` |
| Check to audit log | IDs, codes, counts, hashes and times | Referral text, record text, quotes and error messages | `src/audit/line.py` |

**Personal data stops at the mask.** The model sees placeholders only. The test `test_outcome_planted_personal_data_never_reaches_model` plants personal data and checks each text that the fake model gets.

## Integration

This build reads a synthetic bundle from a file. Each row below is an assumption about the real EHR.

| Part | How it fits | Status |
|---|---|---|
| EHR call | The EHR calls the service when the GP clicks "sign" on a draft referral. The service reads the referral and the record through the FHIR R4 API of the EHR | `[Assumption]` |
| FHIR resources | `ServiceRequest`, `Patient`, `Observation`, `MedicationStatement` and `Condition`, as in the synthetic bundles | `[Assumption]` |
| Result to the GP | The service returns the findings JSON. The EHR shows the findings next to the draft. The GP can send the referral at all times | `[Assumption]` |
| HL7 v2 | Lab results that come only as HL7 v2 messages go through an integration engine that maps them to FHIR `Observation`. The service reads FHIR only. HL7 parsing is in "Not now" (cut tag `hl7`) | `[Assumption]` |
| AI Gateway | In production, the check reads [models.production.yaml](../models.production.yaml): one `openai_compatible` route to the AI Gateway of the company, the extract role only, and the key from the environment. OpenRouter is for synthetic benchmarks only. The code does not change | `[Assumption]` |

## Logs

- Each check writes one JSON line to `out/audit-<day>.jsonl`, one file for each UTC day. A failed check writes one line too. A refused API body writes its own `result`: `unsupported_media_type` (415), `body_too_large` (413) or `bad_bundle` (422). [src/audit/AGENTS.md](../src/audit/AGENTS.md) lists each `result` code.
- The line holds the time, the request ID, the user and a keyed hash (HMAC) of the patient reference.
- It also holds the versions of rules, prompt and model, the route, `degraded`, the count of findings, the latency and 2 hashes.
- The line never holds referral text, record text, a quote or an error message.
- Traces have `include_content=False`. A trace holds no prompt text and no answer text.
- The tests: `test_outcome_one_audit_line_without_content` and `test_audit_line_hashes_the_patient_and_the_texts` in `src/cli/tests/test_cli.py` (R-M10).

## ADR

- [ADR 0001: rules decide, the model only extracts](adr/0001-rules-decide-model-extracts.md). Code sets `conflict` and `outdated`. The model gives a status and a quote, and code checks the quote.
- [ADR 0002: hard limit of 10 s, target of 2 s](adr/0002-model-time-limit-10s.md). The 10 s limit covers the model step, retries and the local fallback included. Over the limit, the check gives the rules-only result. The 2 s value is the target for a warm check.
- [ADR 0007: model choice and local fallback](adr/0007-model-choice-and-local-fallback.md). The local model runs by default. An evaluated OpenRouter model runs on request and gets 6 s. Then the local model answers in the rest of the 10 s.

## NFR table

The targets are mine. The brief does not set them. The cost comes from `uv run python eval/cost.py`.

| NFR | Target and measured |
|---|---|
| Latency of the model call, p95 | Target: 2 s or less, warm. Measured: `p95_latency_s` in [eval/RESULTS.md](../eval/RESULTS.md). The API start sends a warm-up call. Hard limit of the model step: 10 s |
| Latency of the whole check | Target: 2 s or less. Measured: not yet. Each audit line holds `latency_ms`, so a load test can measure it |
| Cost per call | Target: under 0.001 USD. Measured: 0 USD on the local model. Hosted estimate: about 0.000135 USD. The `model_call` event holds `in_tokens` and `out_tokens` |
| Availability | Target: 99.5 % in office hours. Measured: not yet. An outage gives no findings, and the GP can still send |
| Security | Target: only masked text to the model, only hosts on the allowlist. Measured: the gateway refuses both. `make pii-scan` finds 0 strings |
| Access control | Target: the token of the GP, no standing read, the EHR checks the care relationship, mutual TLS to the gateway. Measured: not built. The prototype reads a file |
| Logging under PDL | Target: one EHR AuditEvent for each read, joined by the HMAC patient reference. Measured: the audit line holds the HMAC. No AuditEvent yet |
| Logging | Target: one audit line per check, no free text. Measured: 1 line per check, the fields of `AUDIT_FIELDS` in `src/audit/line.py`, no free text |
| AI service unavailable | Target: after an OpenRouter fault, the local model. Else `degraded: true`, and the send is never blocked. Measured: degraded calls in [eval/RESULTS.md](../eval/RESULTS.md). The tests force each fault |

### NFR sources

| NFR | Source |
|---|---|
| Latency of the model call, p95 | `eval/RESULTS.md`, `eval/calls.jsonl` |
| Latency of the whole check | expected |
| Cost per call | `eval/cost.py`, `models.yaml`, `src/extract/prompts/extract@v2.md` |
| Availability | expected |
| Security | `src/gateway/door.py`, `src/gateway/tests/test_gateway.py` |
| Access control | `src/cli/main.py` |
| Logging under PDL | `src/audit/line.py` |
| Logging | `src/audit/line.py`, `src/audit/tests/test_audit.py` |
| AI service unavailable | `src/cli/tests/test_cli.py`, `docs/adr/0002-model-time-limit-10s.md`, `docs/adr/0007-model-choice-and-local-fallback.md` |

## Test, release, monitor

The output of the model is not deterministic. Thus code checks each answer, a fixed eval set gates each release, and monitoring uses counts from the audit line only.

![CI/CD: the gate on each commit, the checks of the owner and the site](diagrams/ci-cd.svg)

### Test

- **CI with the fake model.** `make check` runs each offline test with a fake model. No test uses the network. A failed test stops the merge.
- **The eval.** `make eval` runs the labelled cases of `eval/cases.yaml` 5 times each on the real model. The thresholds in `eval/thresholds.yaml` decide PASS or FAIL. Only the owner edits that file. `eval/RESULTS.md` holds the result of the last run.
- **The injection case is a hard gate.** Case-19 has an order to the checker in the referral text. Each run must still list each gap (`injection_gaps_listed`).
- **What 20 cases can show.** The Wilson lower bound for 20 of 20 is 0.839. Command: `uv run python -c "from devkit_evals.metrics import wilson; print(wilson(20, 20))"`. Thus 20 cases cannot show a rate of 0.95 or more with 95 % confidence.
- **Proposed gate.** A lower bound of 0.90 or more on 35 or more cases `[Assumption]`. 35 of 35 gives 0.901 with the same function.

### Release

- **Pinned versions.** The prompt file has its version in the name (`src/extract/prompts/extract@v2.md`). The model name comes from the models file. Each output and each audit line holds the versions of the rules, the prompt and the model. A new prompt or model is a new release with a new eval run.
- **Shadow mode.** The service runs next to the GP, and the GP does not see the findings. The team compares the findings with the referrals that come back.
- **A canary at one clinic.** One clinic sees the findings card for 4 weeks `[Assumption]`. The other clinics stay in shadow mode.
- **Approval.** QA/RA signs the intended purpose, the eval result and the risk file before each release to customers.

### Monitor

Each metric comes from a field of the audit line in `src/audit/line.py`, or it is `expected` from another source.

| Metric | Field | Alarm |
|---|---|---|
| Degraded rate per day | `degraded` | More than 5 % of the checks `[Assumption]` |
| Route mix | `route` | A route other than the AI Gateway route |
| Failure codes | `result` | Each `error` or `pii_refused` line |
| Latency p95 per day | `latency_ms` | More than 2 s |
| Findings per check | `n_findings` | A change of the mean by more than 20 % in a week `[Assumption]` |
| Versions in use | `rules`, `prompt`, `model` | A version that no release record names |
| Daily probe | `make probe` (`eval/probe.py`): the 5 test cases of `eval/cases.yaml` through the gateway each morning. The output holds case IDs and codes only | Exit 1: a probe case that does not give its label. The result is also the availability signal |
| Return rate of referrals | `out/feedback.jsonl` from `POST /v1/feedback`: the `dismiss`, `send_anyway` and `accept` actions of each element. The returns: expected from the receiving unit | No fall from the baseline of 1 in 5 `[Brief]` after 3 months |

### Roll back

- One flag, `REFGAP_MODEL_OFF`, turns the model step off (`src/config/settings.py`). The check then makes no model call and gives the rules-only result with `degraded: true`, as in a model fault. The audit line has `route=rules_only` and `result=model_off`.
- The flag needs a restart and no new release. The GP still sees the checklist gaps that code finds. [guide-models.md](guide-models.md) tells how to set the flag.
- A failed daily probe or a FAIL of the eval on a new model version turns the flag on.

## Changed assumptions

| Changed assumption | Effect on the architecture |
|---|---|
| Cloud-only model | The route changes to the AI Gateway or a zero-retention hosted route. The mask and the allowlist stay. A data processing agreement and a duty of secrecy for the supplier are needed. The latency target needs a new measurement |
| Volume times 100 | The check becomes a service with a queue and more than one worker. A local model on one laptop is not enough: a model server or a hosted route is needed. The audit log needs rotation and a store. The cost per call then matters. The gateway gives the token counts of each call in the `model_call` event |
| HL7 v2 only | An integration engine maps HL7 v2 to FHIR `Observation` before the adapter. The rest of the pipeline does not change. The cut tag `hl7` comes back into the plan |
| Own checklist per clinic | The checklist path comes from the receiving clinic. Each clinic owns and signs its YAML file. The schema check of R-M2 stays. The eval needs labelled cases for each checklist |
| Real patient data allowed | A DPIA, the PDL access log and an AuditEvent for each record read become release gates. QA/RA confirms the intended purpose and the MDR status. The synthetic data label in the README changes |
