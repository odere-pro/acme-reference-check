---
description: "Open items of eval."
tags: [todo, eval]
timestamp: 2026-12-08T20:57:14Z
---

# TODO: eval

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| R-M11 shows `eval failed` in `make verify` | `eval/RESULTS.md` shows `pass_k` 0.933 on the dev split, under the threshold 0.95. Case-20 fails in 5 of 5 runs (`ecg`: expected `present`, got `stated_absent`). The test split and the overall result pass | owner |
| The model ladder of R-S2 is not built | `make verify` shows R-S2 as `not built`. Stage 8 cut it at the missed stop point (`eval/evidence.md`, section Cut) | owner |
