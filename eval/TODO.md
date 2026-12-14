---
description: "Open items of eval."
tags: [todo, eval]
timestamp: 2026-12-08T20:57:14Z
---

# TODO: eval

**Bottom line:** 3 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| R-M11 fails on the dev split | `eval/RESULTS.md` (run of 2026-12-14) gives `pass_k` 0.933 on the dev split, under the threshold 0.95. Case-20 fails in 5 of 5 runs (`ecg`: expected `present`, got `stated_absent`). The test split (1.000) and the overall result (0.950) pass. Decision S22 accepts the miss | owner |
| Run the eval of the R-S2 model ladder | `models.yaml` has an OpenRouter route with 3 models, and 6 tests have the mark R-S2. No eval run of these models exists: each `eval/RESULTS*.md` file has only `local/gemma4:e4b-mlx`. `eval/evidence.md` lines 172 to 174 still say that R-S2 is not built | owner |
| Correct the summary of `eval/RESULTS.md` | Lines 16 and 28 say `Overall: PASS` and `Failed thresholds: none`. Line 92 gives FAIL for the dev split. If the kit writes this summary, the fix is in the kit repo `agentic-dev-kit` | owner |
