---
description: "Guide to the privacy feature, which masks personal data before the model sees the text."
tags: [agents, privacy]
timestamp: 2026-12-08T15:39:06Z
---

# privacy

**Bottom line:** `privacy` masks personal data in referral text. Only masked text crosses the gateway.

## Why

A model call must not carry a name, a personal identity number, a phone number or an address. This feature serves R-M4: find the data, replace it, or refuse the call.

## How

| File | What it holds |
|---|---|
| `__init__.py` | The public names: `Identity`, `Masked`, `MaskedText`, `mask`, `insert`, `find_pii`, `has_personal_data`. |
| `mask.py` | The patterns, the `Identity` type, the `MaskedText` type and the functions. |
| `tests/test_mask.py` | The tests of the mask. |
| `tests/fixtures/planted_identity.json` | A synthetic bundle with planted personal data. Do not edit it. |
| `tests/fixtures/case_spacing.json` | A synthetic name in other letter case and spacing. |

- **Removes:** each known value of the `Identity` (names, identity numbers, phones, addresses), in each letter case and with each kind and count of spaces. It also removes each hit of the patterns for identity number, phone, street and postcode.
- **Scope of the patterns:** the patterns of `mask.py` lines 8 to 13 cover Swedish formats only. They find the personal identity number and a phone with `+46` or a leading 0. They also find a street name with a Swedish suffix, such as `gatan` or `vägen`, and the postcode `NNN NN` with a town. The known values of the `Identity` do not depend on a format.
- **Output:** a stable placeholder such as `[PNR-1]`. `Masked.counts` holds the count of each kind.
- **Type:** `mask()` gives `Masked.text` as a `MaskedText`. `insert()` puts a `MaskedText` into a template from code. The gateway and `extract` accept only `MaskedText`, and only this folder makes one (architecture decision record (ADR) [0012](../../docs/adr/0012-masked-text-type.md)).
- **Rules:** `find_pii` returns kinds and never values. Keep the placeholders stable: the same value gives the same placeholder.
- **Run:** `make test`: runs the tests of this folder.
- **Tests:** `src/privacy/tests/test_mask.py`: R-M4.
- **Docs:** `docs/guardrails.md` and `docs/test-plan.md`.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `__init__.py` | module | Mask personal data before the model. Only masked text may cross the gateway. |
| `mask.py` | module | Mask personal data in referral text before any model call. |
| `mask.py` | `insert` | A template from code with masked text in its slot is still masked text. |
