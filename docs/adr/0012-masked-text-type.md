---
description: "The decision that only privacy.mask makes the MaskedText type, and that the gateway and extract accept only MaskedText."
tags: [adr, docs]
timestamp: 2026-12-14T00:40:59Z
---

# ADR 0012: a masked text type before the model

**Bottom line:** only `privacy.mask` will make a `MaskedText`. `Gateway.call` and `extract()` accept only `MaskedText`. The type check then stops unmasked text before it gets to the model, and the runtime check of the gateway stays as the second guard.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14, accepted 2026-12-14 with the type gate and `privacy.insert` |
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

- `privacy/mask.py` holds `MaskedText = NewType("MaskedText", str)`. Only `mask()` and `insert()` call `MaskedText(...)`.
- `insert(template, slot, masked)` puts masked text into a template from code. `fence()` and the prompt use it. The model gets the full prompt, not only the masked text.
- `Gateway.call`, `extract()` and `fence()` accept `MaskedText`.
- `pipeline.check()` masks the text one time and gives the same `MaskedText` to each step.
- The runtime check with `find_pii` in `gateway/door.py` stays.

## Consequences

- `mypy --strict` finds a call to the model with unmasked text.
- The second mask call in `pipeline/wiring.py` goes away.
- A test that calls the gateway directly must call `mask()` first. A test that sends unmasked text on purpose uses `cast(MaskedText, ...)`, so the reader sees the choice.
- `insert()` trusts its template. The template is the prompt file or a constant of the code. The runtime check of the gateway still finds personal data in a template.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The model gets only masked text | `mypy --strict` in `make type`, and a type hint test in `test_architecture.py` | A caller gives a `str` to `Gateway.call`, `extract()` or `fence()`, or one of them accepts a `str` |
| Only `privacy` makes `MaskedText` | `test_architecture.py` in `make test` | `MaskedText(` occurs outside `privacy/mask.py` |
| The gateway refuses personal data | H1, `test_outcome_planted_personal_data_never_reaches_model` | Planted personal data gets to the fake model |

The masked text card added the first 2 gates. H1 existed before.

**Reviewer checks:** none.
