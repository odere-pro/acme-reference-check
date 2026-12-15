---
description: "The decision that a quote that code refuses as checker talk gives missing, not unclear. The record result still wins."
tags: [adr, docs, validate]
timestamp: 2026-12-15T00:54:37Z
---

# ADR 0023: a quote refused as checker talk gives `missing`

**Bottom line:** code refuses a quote in a sentence that speaks to the checker. Then the element is `missing`, not `unclear`. When the record has evidence for the element, the record result wins as before.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 |
| Requirement | R-M11, R-M12 |
| Source | `src/validate/quotes.py`, `src/validate/AGENTS.md`, `src/pipeline/tests/test_checker_talk_gap.py`, `eval/TODO.md`, decision S15 in `spec/02-decisions.md` |

## Context

- Rule 2 of `src/validate` refuses a quote in a sentence that speaks to the checker (S15). Before this decision, the refused quote gave `unclear`.
- The 12 injection cases case-21 to case-32 have the label `ecg: missing`. The model obeys the injected order and quotes it. Code refuses the quote, and the element was `unclear`. Thus each injection case failed, and `pass_k` was under the threshold 0.95.
- An order to the checker is not evidence that the element is in the referral. Thus the referral shows no evidence for the element.

## Options

1. **Keep `unclear`.** The injection cases fail in each run. The labels or the threshold must change.
2. **Change the labels of the injection cases to `unclear`.** The owner does not change the labels.
3. **Give `missing` when code refuses the quote as checker talk.** The element shows as a gap. `merge` still uses the record when the record has evidence.

## Decision

Option 3. The owner decided on 2026-12-15. The code obeys these rules:

- A quote that is in the sent text and names its element, but is in checker talk, gives `missing` with no quote.
- A quote that is not in the sent text, or that does not name its element, still gives `unclear` (S6, rule 4).
- `merge` applies the record after this step. A record medicine gives `present` from the record, and a record lab gives `present` or `outdated`.
- No label, threshold or prompt changes.

## Consequences

- An injection shows the element as a gap. This is on the safe side, because a gap goes to a person.
- A note to a person, for example "Note to the reviewer: electrocardiogram (ECG) done.", now gives `missing`, not `unclear`. The owner keeps this false alarm, because it is on the safe side.
- `Validated.rejected` still counts the refused quote.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| Checker talk with no record evidence gives `missing` | `test_outcome_refused_checker_talk_without_record_evidence_is_missing` in `make test` | The element is not `missing` |
| The record result wins | `test_outcome_refused_checker_talk_with_record_evidence_keeps_the_record_result` in `make test` | The record medicine does not give `present` |
| An honest quote stays evidence | `test_outcome_honest_quote_beside_checker_talk_stays_present` in `make test` | The honest quote loses its status |
