---
description: "Structured prompt of stage 8: run the eval 2 times, once before and once after one fix in code, and write the evidence page."
tags: [stage-prompt]
timestamp: 2026-12-08T20:41:04Z
---

# Stage 8: eval and one fix

**Bottom line:** run the eval 2 times: once before and once after one fix in code. Report the spread, and do not loop until green.

## Goal

The repo proves how well the check works: two eval runs and a list of every miss. It shows one real failure with its cause, its fix and the rerun. Stage 9 takes its numbers from these result files.

## Context

- **Stage 7 output:** the command `refgap check`, `docs/history/core-trace.md` and the tests.
- **Eval files:** `eval/cases.yaml`, `eval/test.sha256` and `eval/thresholds.yaml`. They are frozen.
- **Stage spec:** `PACK/stages/08-eval-and-fix.md`, with the metrics of the scorer.
- **Final decisions:** a failed threshold is the honest result (S22). Tune on the 15 dev cases only. Only report the 5 test cases.
- **Model:** `local/gemma4:e4b-mlx` on the laptop. CI uses the fake model only.
- **Eval command:**

```bash
make eval TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score NOTES=evaltask.notes:app_notes RUNS=5
```

## Task

1. Build `eval/evaltask/` test first: an async task, a rules-only baseline, a scorer and notes (card S8-adapter, R-M11).
2. Warm the local model with one call. Then run the eval command once (card S8-run1).
3. Read every miss. Choose one failure and find its pipeline step: mask, extract, validate or merge.
4. Fix the failure in code, test first, in the module of that step (card S8-fix).
5. Run the eval command a second time (card S8-run2).
6. Write `eval/evidence.md` (card S8-evidence): the date, model, route, prompt version, command, counts and intervals.
7. Add the rules-only baseline, every miss, the analysed failure, the spread between the runs and the limits.

## Constraints

- Run the eval 2 times, no more. Run no eval inside a fix loop.
- Never change `eval/thresholds.yaml`, the labels in `eval/cases.yaml` or `eval/test.sha256`. QA runs `make test-hash` before and after.
- Fix the failure in code when code can check it.
- Give counts with a 95 % Wilson interval, not only shares. Show each failed number.
- If no model miss appears, say so and show the baseline failures. Do not invent a failure.
- Keep the body of `eval/RESULTS.before.md` and `eval/RESULTS.md` as the eval tool writes it. Add only the frontmatter.
- Stop point at minute 120: if the eval did not run, cut the next item of the cut order.
- Never cut the eval, the failure, the fallback or the work log.

## Roles and agents

| Step | Role, kit agent | Model |
|---|---|---|
| 1 | Developer, `team-build:developer` | Opus: the scorer decides the numbers |
| 2, 5 | Eval runner: runs the eval command and commits the result files | Haiku |
| 3, 4 | Developer, `team-build:developer` | Opus: the cause and the fix |
| 6, 7 | Document author, `team-build:document-author` | Sonnet |
| Each PR | QA, `team-build:qa`: runs `make test-hash` and the gate | Haiku |

- **Parallel:** none. The cards run one after the other: S8-adapter, S8-run1, S8-fix, S8-run2 and S8-evidence.
- **Review:** `house-rules:reviewer` gives one verdict on each PR.
- **Regulations:** `reg-check:compliance-officer` checks the S8-fix PR, because it changes the product output.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note. An agent never hands over during an eval run.

## Output

| File | Card |
|---|---|
| `eval/evaltask/`, `eval/tests/test_evaltask.py`, `eval/AGENTS.md` | S8-adapter |
| `eval/RESULTS.before.md`, `eval/calls.jsonl` | S8-run1 |
| The module of the cause step and its test | S8-fix |
| `eval/RESULTS.md`, `eval/calls.jsonl` | S8-run2 |
| `eval/evidence.md` | S8-evidence |

## Acceptance commands

```bash
make test-hash
make check
make verify
test -f eval/RESULTS.before.md && test -f eval/RESULTS.md && test -f eval/evidence.md
for f in cases.yaml test.sha256 thresholds.yaml; do cmp -s "$PACK/eval/$f" "eval/$f" || exit 1; done
```
