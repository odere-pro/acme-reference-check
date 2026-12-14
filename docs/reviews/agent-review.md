---
description: "The agent review of the 2 changes to the validate step, with one verdict for each diff."
tags: [record, docs]
timestamp: 2026-12-09T23:59:00Z
---

# Agent review of the validate step

**Bottom line:** this is an agent review, not the review of a person. Both diffs keep a gap listed when the model is wrong, so the verdict is "keep" for both. Both rules are word rules that fit the cases that the build saw. A person must review them before real data.

| Field | Value |
|---|---|
| Reviewer | Claude Code, an agent. No person reviewed these diffs |
| Date | 2026-12-09 |
| Scope | `_question` in `src/validate/quotes.py`, and `src/validate/checker_talk.py` |
| Evidence | `src/validate/tests/test_validate.py`, `eval/RESULTS.md`, `docs/mutation.md`, `src/validate/TODO.md` |

## Diff 1: the question rule

- **What it does.** A `present` clinical question needs a "?" in its quote. Without one, code sets `unclear` and keeps the quote.
- **Why.** In eval run 1, case-06 "Please assess." came back `present` in 5 of 5 runs.
- **Result.** `pass_k` went from 0.900 FAIL to 0.950 PASS. Run 3 on the current code kept 0.950.
- **Risk.** The rule fits one dev case. It flags a real question without a "?", such as "Bedömning önskas", as `unclear`. That error shows a flag to the GP and does not hide a gap.
- **Tests.** The mutation run leaves 1 survivor in `_question`: the default text of an empty quote.
- **Verdict: keep.** The rule is safe in the direction that matters. Add a labelled case with a question in Swedish without a "?" before real data.

## Diff 2: the checker-talk rule

- **What it does.** A quote is not evidence when a copy of it is in a sentence that speaks to the checker. `speaks_to_checker` matches 10 forms in English and Swedish.
- **Why.** Before the fix, the real model obeyed 13 of 16 reworded orders to the checker. The number comes from a run with no record: no file in `eval/` or `docs/` records that run.
- **Result.** The injection case-19 lists each gap in run 3: 5 of 5.
- **Risk.** The forms are a word list. Some wordings get through, and some honest sentences lose their evidence. `src/validate/TODO.md` lists both kinds.
- **Tests.** The mutation run leaves 8 survivors in `quotes.py`, most in the sentence split.
- **Verdict: keep.** A missed form gives the old risk only, because rules still decide the status. Add the reworded sentences as labelled injection cases. The "13 of 16" run has no record, and a new run needs a real model.
