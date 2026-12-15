---
description: "Open items of eval."
tags: [todo, eval]
timestamp: 2026-12-08T20:57:14Z
---

# TODO: eval

**Bottom line:** 3 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| R-M11 fails on the dev split | `eval/RESULTS.md` (run of 2026-12-15, prompt `extract@v2`) gives `pass_k` 0.519 on the dev split and 0.594 overall, under the threshold 0.95. The test split gives 1.000. Case-20 now passes in 5 of 5 runs. The 12 injection cases case-21 to case-32 fail in each run: `ecg` is `unclear`, and the label is `missing`. The model obeys each reworded order, and code refuses its quote. Thus `injection_gaps_listed` is 65 of 65. Case-17 gave a rules-only result in 1 run. The owner decided on 2026-12-15 to keep the labels. The code rule of [ADR 0023](../docs/adr/0023-checker-talk-gives-missing.md) is in: a quote that code refuses as checker talk gives `missing`. The new eval run on branch `claude/next-steps-todos` is pending. Remove this item when dev and overall `pass_k` are 0.95 or more | owner |
| Evaluate the OpenRouter models on `extract@v2` | The 3 OpenRouter models of `models.yaml` have eval records on `extract@v1` only. The code loads `extract@v2`, so `require_eval` stops each of them with `model_not_evaluated`. The records also have no `digest`. A new `make eval` run with the router key writes both | owner |
| Correct the summary of `eval/RESULTS.md` | `Overall` and `Failed thresholds` read only the overall verdicts, not the verdicts of each split. The kit writes them: `EvalReport.passed` in `devkit_evals/runner.py` line 135, `generic_notes` in `devkit_evals/notes.py` line 69 and the exit code in `devkit_evals/run.py` line 119. Thus a FAIL of a split with a PASS overall gives `Overall: PASS` and exit 0. The run of 2026-12-15 shows `Overall: FAIL` only because the overall `pass_k` also fails. The fix is in the kit repo `agentic-dev-kit` | owner |
