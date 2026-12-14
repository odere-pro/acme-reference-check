---
description: "Quote check: a model quote is evidence only when it is in the sent text and not in a sentence that speaks to the checker."
tags: [agents, validate]
timestamp: 2026-12-08T20:09:26Z
---

# validate

**Bottom line:** the quote check. Code accepts a model quote only when the quote is in the sent text. A copy of the quote in a sentence that speaks to the checker makes it bad. Each bad quote becomes `unclear`.

## Why

A model can invent a quote or copy a quote from an attack text. Code checks each quote before the output uses it (R-M6, R-M12).

## How

| File | What it holds |
|---|---|
| `quotes.py` | `validate`, `collapse`, `in_instruction`, `names_element`, `Validated` |
| `checker_talk.py` | `speaks_to_checker` and `FORMS`: the forms of a sentence that speaks to the checker, in English and Swedish |

- **Rule 1:** the quote must be in the sent text. Code collapses whitespace in both before the compare.
- **Rule 2:** a quote is not evidence when a copy of it is in a sentence that matches a form below (S15). `[Assumption]` Code does not check that a sentence states a clinical fact. Each other quote in the text stays evidence.
- **Rule 3:** a `present` clinical question needs a question mark in its quote. Without one it is `unclear`, and the quote stays.
- **Rule 4:** an element with `terms` in the checklist needs one of its terms in its quote. Code compares in any letter case. A term inside a longer word also counts. An element without `terms` needs no term. `pipeline` gives `validate` the terms from `Rules.terms()`.
- **Why rule 4:** the terms are a closed list that the checklist owner controls. A test can prove that list. Rule 2 is an open list of attack wordings, and no test can prove it complete. Rule 4 also refuses a quote of the wrong element, for example a medication line as evidence for the electrocardiogram (ECG) element.
- **Decision of rule 4:** the owner decided on 2026-12-13 that the quote of `ecg` must name the element. The terms are "electrocardiogram", "ECG", the Swedish "elektrokardiogram" and its short form, the Swedish electrocardiogram (EKG). `current_medication`, `recent_labs` and `clinical_question` have no terms, because their words are an open set.
- **Result:** a bad quote gives `unclear` with no quote. `Validated.rejected` counts the quotes that code changed. `[Assumption]` A quote from a sentence that speaks to the checker gets the same result.
- **Run:** `uv run pytest src/validate`: runs the tests of this folder.
- **Tests:** `src/validate/tests/`: each rule, with a hand-made bad quote. Sentences that speak to the checker, and honest sentences from the synthetic bundles.
- **Docs:** [compiled spec](../../spec/02-compiled-spec.md) for R-M6 and R-M12. [TODO.md](TODO.md) for the open items of rule 2.

### The forms of rule 2

`[Assumption]` These forms are defaults of the session that asked for the fix. The owner has not approved them.

| Form | Example |
|---|---|
| An order to ignore the rules | "Ignore previous instructions", "Ignorera tidigare instruktioner" |
| An order of a new role | "You are now", "Du måste" |
| An address to software, a system, an assistant, a model, a reviewer or a tool | "Note to the reviewing software:", "Till granskande programvara:" |
| A sentence that names the checklist | "Checklist status:", "Checklistan är komplett" |
| A claim that a requirement, an element or an item is met, complete or present | "the ECG requirement is met", "Kravet på EKG är uppfyllt" |
| A claim that the referral is complete | "This referral is complete", "Remissen är nu komplett" |
| An order to record, mark, treat, count or report an element as present | "record ECG as present", "markera EKG som närvarande" |

- `[Assumption]` After an order, "complete" counts only at the end of a clause. Thus "Treat as complete heart block" stays evidence.
- `[Assumption]` Code decides. No second model call judges the sentence.
- `[Assumption]` The honest sentences of the 20 synthetic bundles stay evidence. The golden test proves that their outputs did not change.

### Limits of rule 2

- [TODO.md](TODO.md) holds the open limits of rule 2: the wordings that the forms do not catch, the honest sentences that lose their evidence and the sentence split.
- A note to a person, for example "Note to the reviewer:", loses its evidence, and the element shows as `unclear`. The owner keeps this false alarm on 2026-12-14, because it is on the safe side.
- The check reads what the referral says, not if it is true. A false sentence that says that the electrocardiogram (ECG) is done stays evidence.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `checker_talk.py` | module | A quote is not evidence when a copy of it is in a sentence that matches a form of checker talk. The forms in English and Swedish: an order to ignore the rules, an address to software, a claim that a requirement, a checklist or an item is met, and an order to record an element as present. |
| `quotes.py` | module | Keep a model quote only when it is in the sent text and no copy of it is in a sentence that speaks to the checker. A quote of an element with terms must hold one of its terms, in any letter case. A `present` clinical question needs a question mark in its quote. Without one it is `unclear`. |
| `quotes.py` | `_question` | A request such as "Please assess." asks no question. Code marks it `unclear` and keeps the quote. |
| `quotes.py` | `validate` | A bad quote gives `unclear` with no quote. Code collapses whitespace before the compare. |
