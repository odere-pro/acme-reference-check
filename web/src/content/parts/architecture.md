---
description: "The site page of the target architecture: the diagrams, the integration, the key decision, the NFRs and the latency budget."
tags: [presentation, architecture]
timestamp: 2026-12-10T15:00:00Z
---

# Target architecture

The EHR calls a check service when the GP signs. Only masked text leaves the service, and only through the AI Gateway.

{{diagram: target-architecture}}

| Box of the diagram | Read more in |
|---|---|
| Mask and Validate | [Data flow](#data-flow) |
| AI Gateway and Model | [Model call](#model-call) |
| Merge | [The key decision](#the-key-decision) |
| FHIR R4 API and Sign hook | [Integration](#integration) |
| Rules-only result | [When the AI is unavailable](#when-the-ai-is-unavailable) |
| Audit line | [Audit line](#audit-line) |
| Monitoring | [Monitor](#monitor) |

## Data flow

{{diagram: data-flow}}

- The record never goes to the model. Only the masked referral text does.
- Personal data stops at the mask. The gateway refuses text that still has it.
- The model has no tools. Code keeps a quote only when it is in the sent text.
- The audit line holds IDs, codes, counts, hashes and times. It holds no text.

## Patterns

The table gives the label of each pattern on the diagrams.

{{diagram: module-layout}}

{{diagram: model-call}}

{{patterns}}

{{pattern_why}}

{{sidecar}}

{{diagram: retry-timeline}}

{{diagram: circuit-breaker}}

## Integration

- **FHIR R4:** the service reads the record with the token of the GP.
- **HL7 v2:** an integration engine maps lab messages to FHIR `Observation` first.
- **AI Gateway:** one route in `models.production.yaml`. The code does not change.
- **Sign hook:** the EHR calls the service at "sign". The GP can always send.

## The key decision

| Part | ADR 0001: rules decide, the model only extracts |
|---|---|
| Context | A model can be wrong, and it cannot prove its answer |
| Options | The model decides each status. Rules only. Rules decide, and the model finds text |
| Decision | Code decides each fact. The model gives a status and an exact quote. Code checks the quote |
| Consequences | Each finding has evidence. The rules-only result is the fallback. The recall of `unclear` depends on the model |

## NFRs

{{nfr}}

## Latency budget

{{latency}}

## CI/CD

Each commit and each pull request (PR) runs the same gate, `make check`. The checks with a real model run only on the computer of the owner.

{{diagram: ci-cd}}

| Check | Where it runs | What it proves |
|---|---|---|
| `make test` | Each commit, CI | Outcome and unit tests with a fake model, a fixed clock and no network |
| `make lint`, `make type` and the kit lints | Each commit, CI | Style, types, no comments, STE, folder layout |
| `make regcheck` | Each commit, CI | The rules of each declared regulation |
| `make pii-scan`, `make secrets` | Each commit, CI, the site | No personal data and no key in the repo |
| `make eval` | Owner only | 32 labelled cases, 5 runs on the real model, against the thresholds |
| `make test-model` | Owner only | End-to-end tests with the real local model |

The workflows are in `.github/workflows/ci.yml` and `.github/workflows/pages.yml`.

## Test, release, monitor

### Test

- The injection case is a hard gate.
- A real-model result is a new eval run, not a CI result.

### Release

- The prompt and the model have pinned versions. A new version needs a new eval run.
- Shadow mode first, then one clinic as a canary.
- QA/RA signs the intended purpose, the eval and the risk file.

### Monitor

- Counts from the audit line only: degraded rate, route, latency p95 and one code for each fault (`time_out`, `model_error`, `bad_schema`).
- One random check ID joins the header, the audit line and the log.
- The log and the trace spans hold codes and times only. Spans print to the console today. An export with the OpenTelemetry protocol (OTLP) is an open item.
- A daily probe of 5 golden cases through the gateway.
- One flag turns the model step off. The rules-only result stays.

## When the AI is unavailable

{{diagram: ai-unavailable}}

### Model fallback

`REFGAP_PROVIDER` and `REFGAP_MODEL` select the model. The default is `local/gemma4:e4b-mlx`. The local model is the fallback of an OpenRouter model.

| Step | What happens |
|---|---|
| 1 | The start check stops a bad choice with `bad_config`, `model_missing`, `key_missing` or `model_not_evaluated`, before any model call |
| 2 | The selected model gets the call. A bad schema gets 2 retries on the same model. An OpenRouter model gets 6 s |
| 3 | After an error, a time-out or a bad schema of an OpenRouter model, the local default model answers in the rest of the 10 s |
| Last | After a fault of the local model, code gives the rules-only result with `degraded: true` |

- The model step has a hard limit of 10 s, retries and fallback included. The target for a warm check is 2 s at p95.
- A refusal stops the model step with no fallback. The GP still sees the gaps that code finds.
- The API refuses a model that is not local.
- The output and the audit line name the model that answered, and the audit line names the fault code.
- The log events `app_start` and `model_fallback` name the models.
