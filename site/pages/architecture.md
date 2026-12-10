---
description: "The site page of the target architecture: the diagrams, the integration, the key decision, the NFRs and the latency budget."
tags: [presentation, architecture]
timestamp: 2026-12-10T15:00:00Z
---

# Target architecture

The EHR calls a check service when the GP signs. Only masked text leaves the service, and only through the AI Gateway.

{{diagram: target-architecture}}

## Data flow

{{diagram: data-flow}}

- The record never goes to the model. Only the masked referral text does.
- Personal data stops at the mask. The gateway refuses text that still has it.
- The model has no tools. Code keeps a quote only when it is in the sent text.
- The audit line holds IDs, codes, counts, hashes and times. It holds no text.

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
| `make eval` | Owner only | 20 labelled cases, 5 runs on the real model, against the thresholds |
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

- Counts from the audit line only: degraded rate, route, failure codes, latency p95.
- A daily probe of 5 golden cases through the gateway.
- One flag turns the model step off. The rules-only result stays.

## When the AI is unavailable

{{diagram: ai-unavailable}}

### Model fallback

The gateway tries the models of a chain in order. `models.yaml` sets each chain.

| Step | Chain 1 | Chain 2 |
|---|---|---|
| 1 | `openrouter/deepseek-v4-flash` | `openrouter/gemma-4-26b-a4b-parasail` |
| 2 | `openrouter/gemma-4-26b-a4b-parasail` | `openrouter/mistral-small-3.2-24b` |
| 3 | `local/gemma4:e4b-mlx` | `local/gemma4:e4b-mlx` |
| Last | Rules only, `degraded: true` | Rules only, `degraded: true` |

- The next model starts when a model fails. The full call has a limit of 10 s.
- When each model fails, code gives the rules-only result. The GP still sees the gaps that code finds.
- `models.yaml` also sets a switch time for each step, but the gateway does not use it yet. [src/gateway/TODO.md](../../src/gateway/TODO.md) holds this open item.
