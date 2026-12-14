---
description: "Open items of eval."
tags: [todo, eval]
timestamp: 2026-12-08T20:57:14Z
---

# TODO: eval

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| R-M11 fails on the dev split | `eval/RESULTS.md` (run of 2026-12-14) gives `pass_k` 0.933 on the dev split, under the threshold 0.95. Case-20 fails in 5 of 5 runs (`ecg`: expected `present`, got `stated_absent`). The test split (1.000) and the overall result (0.950) pass. Decision S22 accepts the miss | owner |
| Correct the summary of `eval/RESULTS.md` | The summary says `Overall: PASS` and `Failed thresholds: none`, but the row of the dev split gives FAIL. If the kit writes this summary, the fix is in the kit repo `agentic-dev-kit` | owner |
