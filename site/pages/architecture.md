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

## Test, release, monitor

### Test

- `make check` runs each offline test with a fake model.
- `make eval` runs 20 labelled cases 5 times on the real model. The owner sets the thresholds.
- The injection case is a hard gate.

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

## Read more

- [The architecture in full](../../docs/architecture.md)
- [The system design](../../docs/system-design.md)
- [ADR 0002: the time limit of 10 s](../../docs/adr/0002-model-time-limit-10s.md)
