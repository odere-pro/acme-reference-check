---
description: "The pipeline of small steps, the mask before the gateway, and the rules-only result when the model fails."
tags: [architecture, pipeline]
timestamp: 2026-12-08T21:06:42Z
---

# Architecture

**Bottom line:** the check is a pipeline of small steps in code. Personal data stops at the mask, and only masked text goes through the one gateway to the model. When the model fails or is slow, the check gives a rules-only result and never blocks the send. The measured p95 latency of the model call is 0.857 s against a target of 2 s. The cost per call is 0 dollars (USD) on the local model, but the token counts are not measured. Availability is not measured.

| Field | Value |
|---|---|
| Part | Part 3 of the presentation, about 7 min |
| Input | [system-design.md](system-design.md), [eval/RESULTS.md](../eval/RESULTS.md), `eval/calls.jsonl`, `models.yaml`, the code in `src/` |
| Decision | [ADR 0001](adr/0001-rules-decide-model-extracts.md): rules decide, the model only extracts. [ADR 0002](adr/0002-model-time-limit-10s.md): time limit of 10 s |
| Regulations | [regulations-result.md](regulations-result.md) |
| Lint | `uv run python scripts/spec_lint.py --sources docs/architecture.md` |
| Next file | [docs/presentation/slides.md](presentation/slides.md), slides 7 and 8 |

## Target product

The target product is a check service that the EHR calls when the GP signs a draft referral. The service reads the record with the token of the GP. Only masked text leaves the service, and only through the AI Gateway. Each part with the tag `[Assumption]` needs a decision by Acme.

```mermaid
flowchart LR
    GP["GP in the EHR: signs a draft referral"] --> HOOK["Sign hook: CDS Hooks order-sign [Assumption]"]
    HOOK --> SVC["Check service"]
    SVC -->|"FHIR R4 read with the GP token"| FHIR["EHR FHIR API: ServiceRequest, Patient, Observation, MedicationStatement, Condition, DocumentReference"]
    FHIR --> SVC
    SVC --> MASK["Mask: personal data stops here"]
    MASK -->|"masked text only"| AIG["AI Gateway: the only exit to a model"]
    AIG --> LLM["Model"]
    LLM --> AIG
    AIG --> MERGE["Merge: code decides each status"]
    SVC --> MERGE
    MERGE --> CARD["Findings card next to the draft"]
    CARD --> GP
    LAB["Lab system"] -->|"HL7 v2 ORU^R01"| ENG["integration engine"]
    ENG -->|"FHIR Observation"| FHIR
    SVC -.-> AUD["Audit line: IDs, codes, counts, hashes"]
    FHIR -.-> AE["EHR AuditEvent for each read"]
    AUD -.-> MON["Monitoring: counts only"]
```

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
| AI Gateway and model call | 1.50 | Measured p95 on the local model, warm: 0.857 s in run 2 and 1.723 s in run 3 (`eval/RESULTS.md`). Run 3 is over this budget. The gateway hop adds `[Estimate]` |
| Quote check and merge | 0.01 | `[Estimate]` code only |
| Findings card to the EHR | 0.10 | `[Estimate]` |
| **Sum** | **1.98** | Target 2 s or less |

The model step decides the budget. Run 3 on a laptop is over the budget of the step. Thus the target product needs a model server or a hosted route with a measured p95 of 1.5 s or less.

## Diagram

The solid arrows are the normal path. The dotted arrows are the fallback path. In the boxes from `bundle` to `audit`, the word before the colon is the feature folder in `src/`. The code that joins the steps and gives the fallback is in `src/pipeline/wiring.py`.

```mermaid
flowchart LR
    EHR[EHR: FHIR R4 bundle] --> A[bundle: adapter]
    A --> R[rules: checklist]
    A --> E[rules: record check]
    A --> M[privacy: mask]
    M -->|masked text only| G[gateway: one model door]
    G --> X[extract: model, status and quote]
    X --> V[validate: quote in sent text]
    R --> J[merge: record wins for facts]
    E --> J
    V --> J
    J --> O[cli: output JSON to the GP]
    J --> L[audit: one line, no free text]
    G -. refusal, error, time-out .-> F[fallback: rules only, degraded true]
    X -. bad JSON after 2 retries .-> F
    F --> J
```

## Data flow

| Line | Data that crosses the line | Data that never crosses the line | Code |
|---|---|---|---|
| EHR to adapter | The FHIR bundle: referral text, patient, observations, medicines, conditions | Nothing is stored. The adapter reads one bundle per check | `src/bundle/adapter.py` |
| Adapter to rules and record check | The record parts and the checklist elements | The record does not go to the model | `src/rules/` |
| Mask to gateway | The referral text with placeholders for name, personnummer, phone and address | The 4 kinds of personal data. The gateway refuses text that still has them | `src/privacy/mask.py`, `src/gateway/door.py` |
| Gateway to model | The masked text inside `<untrusted_referral>` tags and the prompt `extract@v1` | The record, the identity and the audit key. Hosts off the allowlist are refused | `src/gateway/door.py` |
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

- Each check writes one JSON line to `out/audit.jsonl`. A failed check writes one line too.
- The line holds the time, the request ID, the user and a keyed hash (HMAC) of the patient reference.
- It also holds the versions of rules, prompt and model, the route, `degraded`, the count of findings, the latency and 2 hashes.
- The line never holds referral text, record text, a quote or an error message.
- Traces have `include_content=False`. A trace holds no prompt text and no answer text.
- The tests: `test_outcome_one_audit_line_without_content` and `test_audit_line_hashes_the_patient_and_the_texts` in `src/cli/tests/test_cli.py` (R-M10).

## ADR

- [ADR 0001: rules decide, the model only extracts](adr/0001-rules-decide-model-extracts.md). Code sets `conflict` and `outdated`. The model gives a status and a quote, and code checks the quote.
- [ADR 0002: time limit of 10 s](adr/0002-model-time-limit-10s.md). Over the limit, the check gives the rules-only result.

## NFR table

Each row has a Source cell with an existing file path or the word `expected`. The cost comes from `uv run python eval/cost.py`.

| NFR | Target | Measured | Status | Source |
|---|---|---|---|---|
| Latency of the model call, p95 | 2 s or less | 1.723 s (run 3, 100 calls, local model, warm). Run 2 gave 0.857 s. The cold first call took 8.3 s | PASS for warm calls. A cold call fails the target: warm the model first | `eval/RESULTS.md`, `eval/calls.jsonl` |
| Latency of the whole check | 2 s or less | Not measured. The audit line holds `latency_ms` for each check | Not measured | expected |
| Cost per call | Under 0.001 USD per call `[Assumption]` | 0.000000 USD on the local model. `[Estimate]` for a hosted model: about 500 tokens in and 100 tokens out, from the prompt of 1674 characters and a referral of about 250 characters at 4 characters per token. At the price of `openrouter/gemma-4-26b-a4b` in `models.yaml` (0.15 and 0.60 USD per million tokens) this is about 0.000135 USD per call. The gateway gives no token counts | Estimate only. Tokens not measured | `eval/cost.py`, `models.yaml`, `src/extract/prompts/extract@v1.md` |
| Availability | 99.5 % in office hours `[Assumption]`. An outage gives no findings, and the GP can still send | No number. Availability needs a measurement over time, and this build has none | Not measured | expected |
| Security | Only masked text to the model. Hosts on the allowlist only | The gateway refuses unmasked text and hosts off the allowlist. `make pii-scan` finds 0 strings | PASS | `src/gateway/door.py`, `src/gateway/tests/test_gateway.py` |
| Access control | The service reads FHIR with the own token of the GP, with no standing read of all patients. The EHR checks the care relationship (PDL 4 kap 1 §), blocks and consent. A service identity and mutual TLS protect the path to the gateway. Each value is `[Assumption]` | The prototype uses the fixed user `cli-user` (`src/cli/main.py:23`) and reads a file | Not built | `src/cli/main.py` |
| Logging under PDL | An EHR AuditEvent for each read, joined to the audit line through the HMAC patient reference. The law and the retention are `[Assumption]` until QA/RA confirms them | The audit line holds `patient_ref` as an HMAC. No AuditEvent is written | Not built | `src/audit/line.py` |
| Logging | One audit line per check, no free text | 1 line per check, 14 fields, no free text | PASS | `src/audit/line.py`, `src/audit/tests/test_audit.py` |
| AI service unavailable | Rules-only result with `degraded: true`. The send is never blocked | 0 of 100 eval calls degraded. The tests force each fault and check exit 0 | PASS | `src/cli/tests/test_cli.py`, `docs/adr/0002-model-time-limit-10s.md` |

## Test, release, monitor

- **Eval gate.** `make eval` runs 20 cases 5 times each. The thresholds in `eval/thresholds.yaml` decide PASS or FAIL. Only the owner edits that file. Run 2 passes each overall threshold. The dev split fails `pass_k` with 0.933 (`eval/evidence.md`).
- **Pinned prompt and model.** The prompt file has its version in the name (`src/extract/prompts/extract@v1.md`). The model name comes from `models.yaml`. Each output and each audit line holds the versions of the rules, the prompt and the model. A change of the prompt or the model is a new release and needs a new eval run.
- **`pass_k` as a release number.** A release needs `pass_k` of 0.95 or more: the same result in 5 of 5 runs for each case. Run 2 has 0.950 overall.
- **Drift watch.** In production, count `degraded: true` and the status mix per week from the audit lines. A change in the mix starts an eval run on new labelled cases. The audit line holds no text, so the watch uses counts only.

## Changed assumptions

| Changed assumption | Effect on the architecture |
|---|---|
| Cloud-only model | The route changes to the AI Gateway or a zero-retention hosted route. The mask and the allowlist stay. A data processing agreement and a duty of secrecy for the supplier are needed. The latency target needs a new measurement |
| Volume times 100 | The check becomes a service with a queue and more than one worker. A local model on one laptop is not enough: a model server or a hosted route is needed. The audit log needs rotation and a store. The cost per call then matters, so the gateway must give token counts |
| HL7 v2 only | An integration engine maps HL7 v2 to FHIR `Observation` before the adapter. The rest of the pipeline does not change. The cut tag `hl7` comes back into the plan |
| Own checklist per clinic | The checklist path comes from the receiving clinic. Each clinic owns and signs its YAML file. The schema check of R-M2 stays. The eval needs labelled cases for each checklist |
| Real patient data allowed | A DPIA, the PDL access log and an AuditEvent for each record read become release gates. QA/RA confirms the intended purpose and the MDR status. The synthetic data label in the README changes |
