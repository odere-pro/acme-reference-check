---
description: "The decision that only privacy.mask makes the MaskedText type, and that the gateway and extract accept only MaskedText."
tags: [adr, docs]
timestamp: 2026-12-14T00:40:59Z
---

# ADR 0012: a masked text type before the model

**Bottom line:** only `privacy.mask` will make a `MaskedText`. `Gateway.call` and `extract()` accept only `MaskedText`. The type check then stops unmasked text before it gets to the model, and the runtime check of the gateway stays as the second guard.

| Field | Value |
|---|---|
| Status | Proposed. It becomes Accepted when the masked text card adds its gates |
| Date | 2026-12-14 |
| Requirement | R-M4 |
| Source | `src/privacy/mask.py`, `src/gateway/door.py`, `src/extract/step.py`, `src/pipeline/wiring.py` |

## Context

`Gateway.call` and `extract()` accept each `str`. The gateway finds personal data with `find_pii` at runtime and refuses the call (architecture decision record (ADR) [0001](0001-rules-decide-model-extracts.md)). Thus a missing mask is found only when a test or a user runs that path. `pipeline.check()` also masks the same text 2 times.

## Options

1. **Runtime check only.** The current state.
2. **A wrapper class with a private constructor.** Strong, but each call must unwrap the text.
3. **A `NewType` that only `mask()` makes.** The type check finds a missing mask, and the value stays a `str` at runtime.

## Decision

Option 3. The code will obey these rules:

- `privacy/mask.py` holds `MaskedText = NewType("MaskedText", str)`. Only `mask()` calls `MaskedText(...)`.
- `Gateway.call`, `extract()` and `fence()` accept `MaskedText`.
- `pipeline.check()` masks the text one time and gives the same `MaskedText` to each step.
- The runtime check with `find_pii` in `gateway/door.py` stays.

## Consequences

- `mypy --strict` finds a call to the model with unmasked text.
- The second mask call in `pipeline/wiring.py` goes away.
- A test that calls the gateway directly must call `mask()` first, or use a fixture of masked text.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The model gets only masked text | `mypy --strict` in `make type` | A caller gives a `str` to `Gateway.call`, `extract()` or `fence()` |
| Only `mask()` makes `MaskedText` | `test_architecture.py` in `make test` | `MaskedText(` occurs outside `privacy/mask.py` and outside `tests/fixtures/` |
| The gateway refuses personal data | H1, `test_outcome_planted_personal_data_never_reaches_model` | Planted personal data gets to the fake model |

The masked text card adds the first 2 gates. H1 exists now.

**Reviewer checks:** none.
