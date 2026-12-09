---
description: "The decision that code decides each fact and the model only finds text and gives a quote."
tags: [adr, docs]
timestamp: 2026-12-08T15:31:44Z
---

# ADR 0001: rules decide, the model only extracts

**Bottom line:** code decides each fact of a finding. The model only finds text and gives an exact quote. Code checks each quote before the output uses it.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-08 |
| Requirements | R-M3, R-M5, R-M6, R-M7, R-M9, R-M12 |
| Decisions | S5, S6, S7, S15 |

## Context

A referral is free text. The check must find 4 elements in it and compare the text with the record. The check must not invent a fact and must not give medical advice. A model can invent a quote, and injection text can tell a model to mark a referral complete. The check must give a result when the model is down.

## Options

1. **Model decides.** The model reads the text and the record and gives each status. Few lines of code. The model can invent facts, and injection text can change the result. No result when the model is down.
2. **Rules only.** Code finds each element with keywords. Deterministic. Free text with negation and implied items gives many wrong results.
3. **Rules decide, the model only extracts.** The model gives a status and an exact quote per element. Code checks the quote, decides `conflict` and `outdated` from the record, and merges.

## Decision

Option 3.

- The checklist, the record check, `conflict` and `outdated` are code. No rule calls a model (S7).
- The model returns `present`, `stated_absent`, `missing` or `unclear` with an exact quote, in a closed schema (R-M5).
- A quote that is not in the sent text becomes `unclear` with evidence `null` (R-M6, S6).
- A quote inside an instruction-like sentence is not evidence (R-M12, S15).
- When the model fails, the rules still give a result with `degraded: true` (R-M9).

## Consequences

- `[Assumption]` Code refuses a quote from a sentence that speaks to the checker, in English and Swedish (S15). The forms in `src/validate/checker_talk.py` are a word list, so a new wording can get through. Before the fix of 2026-12-09, a reworded injection hid the electrocardiogram (ECG) gap.
- The check reads what the referral says, not if it is true. A false clinical sentence stays evidence.
- Each model finding has an exact quote that a person can check.
- The rules-only result is the eval baseline and the fallback.
- The model cannot use its own clinical knowledge. An implied item, for example "usual statin", stays `unclear`.
- A change of the checklist is a code and data change with a test, not a prompt change.
