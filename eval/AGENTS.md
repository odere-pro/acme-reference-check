---
description: "The eval folder: the labelled cases, the thresholds, the results of the model runs and the code that scores them."
tags: [agents, eval]
timestamp: 2026-12-08T15:23:51Z
---

# eval

**Bottom line:** `eval/` holds the labelled cases, the pass thresholds and the results of the real-model runs for requirement R-M11. The test split does not change after its hash in `eval/test.sha256`.

## Why

The eval measures if the model step finds the gaps of a referral and gives quotes that code can check. It serves R-M11 and R-M12. A fixed test split and fixed thresholds stop a tune of the result.

## How

| File | What it holds |
|---|---|
| `cases.yaml` | The labelled cases: the 20 cases of the input pack (15 dev, 5 test) and the injection cases (dev) |
| `injection.py` | The seeded generator of the injection bundles and their cases. Same seed, same bytes. Run: `uv run python eval/injection.py` |
| `thresholds.yaml` | The pass thresholds, for example `pass_k` of 0.95 |
| `test.sha256` | The bare digest of the test split |
| `RESULTS.md` | The generated results of the last run. Do not edit by hand |
| `calls.jsonl` | The log of the model calls: IDs, times and token counts. No text |
| `evaltask/` | The adapter of the kit: `task.py` (the model task and the rules-only baseline), `scorer.py`, `notes.py` |
| `bench.py` | The p95 of the whole check through the local API, from the `Server-Timing` header. It adds one row with the code hash to `bench.jsonl`. Opt-in: `make bench` |
| `probe.py` | The daily probe: the 5 test cases through the gateway, scored with `evaltask/scorer.py`. It prints case IDs and codes only and exits 1 when a case does not give its label. Opt-in: `make probe` |
| `cost.py` | The cost per model call. It reads `eval/calls.jsonl` and the prices of `models.yaml`. It marks a model with 0 tokens `tokens=not_measured` |
| `eval/tests/` | Tests of `cost.py`, `bench.py`, `probe.py` and of `evaltask/` |
| `TODO.md` | Open items of the eval |

- **Rules:** do not change `cases.yaml`, `thresholds.yaml` or the test split to get a pass. `task.py` runs `pipeline.wiring.check`, the same code as the CLI, and keeps each model output in memory only.
- **Code hash:** `evaltask/stamp.py` hashes the code that the eval runs: the import closure of `pipeline` and `gateway.clients`, the prompt, the checklist and `models.yaml`. An entry point such as `src/cli` or the audit writer in `src/pipeline/trail.py` is not in the hash. A change in the hash needs a new eval run.
- **Run:** `make eval TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score NOTES=evaltask.notes:app_notes RUNS=5` uses a real model and tokens. It is opt-in: `make check` does not run it.
- **Run:** `make label-check` checks the labels of `cases.yaml`. `make test-hash` compares `eval/test.sha256` with the test split.
- **Run:** `python eval/cost.py` prints one cost line per model. Exit code 2 means an input file cannot be read.
- **Local only:** CI runs no eval and no test with the pytest mark `eval`. The tests in `eval/tests/` and the freshness test in `scripts/tests/test_results_fresh.py` have this mark. `make test` and `make check` do not run them. A CI step fails when a workflow calls an eval target.
- **Run:** `make eval-check` runs the tests with the mark `eval`, `make label-check` and `make test-hash`. It calls no model. Run it on your computer before you push a change in `eval/`, in `src/` code that the code hash covers, or in `eval/RESULTS.md`. When the freshness test fails, the code hash changed: run `make eval` again.
- **Tests:** `eval/tests/` proves the cost script, the adapter with the fake model and the injection generator.
- **Docs:** `spec/02-compiled-spec.md` (R-M11, R-S2), `docs/test-plan.md`.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `evaltask/stamp.py` | `code_hash` | The hash covers the code that the eval runs, the prompt, the checklist and models.yaml, not the tests. |
