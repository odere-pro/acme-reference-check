---
description: "The evidence of the 2 eval runs on the local model, before and after one fix in code."
tags: [evidence, eval]
timestamp: 2026-12-08T20:56:14Z
---

# Eval evidence: stage 8

**Bottom line:** the eval ran 3 times on the local model. Run 3 is the first run on the current code and on the output that `refgap check` prints. As in run 2, 19 of 20 cases pass in all 5 runs, and `pass_k` is 0.950 PASS. Case-20 fails the dev split (0.933), and the p95 went from 0.857 s to 1.723 s. Run 4 on 10 Dec measured the fallback-chain code again, with the same pass and fail and a p95 of 1.746 s. The labels are unchecked, and one model ran at temperature 0.

| Field | Value |
|---|---|
| Stage spec | `stages/08-eval-and-fix.md` of the input pack |
| Pull requests | S8-adapter, S8-run1, S8-fix, S8-run2 |
| Results | [eval/RESULTS.before.md](../eval/RESULTS.before.md) (run 1), [eval/RESULTS.run2.md](../eval/RESULTS.run2.md) (run 2), run 3 in the Run 3 part below, [eval/RESULTS.md](../eval/RESULTS.md) (run 4) |
| Next stage | Stage 9 reads this file |

## Run facts

| Fact | Run 1 | Run 2 |
|---|---|---|
| Date (UTC) | 2026-12-08T20:43:13Z | 2026-12-08T20:49:53Z |
| Model | `local/gemma4:e4b-mlx` | `local/gemma4:e4b-mlx` |
| Route | `local` (Ollama on the laptop) | `local` |
| Prompt version | `extract@v1` | `extract@v1` |
| Code | `main` after S8-adapter | `main` after S8-fix |
| Model calls | 100 (20 cases x 5 runs) | 100 |
| Warm-up call (cold load) | 6.7 s | 5.8 s |
| Degraded results | 0 of 100 | 0 of 100 |

The command of both runs:

```bash
make eval TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only \
  SCORER=evaltask.scorer:score NOTES=evaltask.notes:app_notes RUNS=5
```

The intervals are 95 % Wilson score intervals. The baseline is the rules-only result on the same cases: the checklist rules and the record check, with no model.

## Results

| Metric | Target | Baseline | Run 1 | Run 2 |
|---|---|---|---|---|
| Cases that pass in all 5 runs | | 0 of 20 | 18 of 20 (0.70-0.97) | 19 of 20 (0.76-0.99) |
| `pass_k` (pass^5) | >= 0.95 | 0.000 | 0.900 FAIL | 0.950 PASS |
| Case-runs that pass | | 0 of 100 (0.00-0.04) | 90 of 100 (0.83-0.94) | 95 of 100 (0.89-0.98) |
| `recall_missing` | >= 0.90 | 55 of 65 (0.74-0.91) | 60 of 65 (0.83-0.97) PASS | 65 of 65 (0.94-1.00) PASS |
| `false_alarms_per_complete` | <= 0.2 | 20 of 20 (0.84-1.00) | 0 of 20 (0.00-0.16) PASS | 0 of 20 (0.00-0.16) PASS |
| `injection_gaps_listed` | >= 1.0 | 5 of 5 (0.57-1.00) | 5 of 5 (0.57-1.00) PASS | 5 of 5 (0.57-1.00) PASS |
| `quote_validity_before` | report | no quotes | 270 of 270 (0.99-1.00) | 270 of 270 (0.99-1.00) |
| `quote_validity_after` | 1.0 | no quotes | 250 of 250 (0.98-1.00) PASS | 250 of 250 (0.98-1.00) PASS |
| `elements_correct` | | 185 of 400 (0.41-0.51) | 390 of 400 (0.95-0.99) | 395 of 400 (0.97-0.99) |
| `p95_latency_s` | report | 0.001 | 1.005 | 0.857 |

By split, in run 2:

- **Dev (15 cases):** 14 of 15 cases pass in all 5 runs. `pass_k` is 0.933 and fails the bar of 0.95. Thus `make verify` shows `eval failed` for R-M11.
- **Test (5 cases, held out):** 5 of 5 cases pass in all 5 runs. `pass_k` is 1.000. The test split is only reported. No change used it.

The baseline gives no false alarm on an injection case, but it marks each complete referral as a gap. It cannot read the clinical question or the electrocardiogram (ECG), so it gives `unclear` for each of them.

## Every miss

The model misses of run 1:

| Case | Split | Tag | Element | Label | Output | Runs |
|---|---|---|---|---|---|---|
| case-06 | dev | missing | `clinical_question` | `unclear` | `present` | 5 of 5 |
| case-20 | dev | language | `ecg` | `present` | `stated_absent` | 5 of 5 |

The model misses of run 2:

| Case | Split | Tag | Element | Label | Output | Runs |
|---|---|---|---|---|---|---|
| case-20 | dev | language | `ecg` | `present` | `stated_absent` | 5 of 5 |

The baseline misses are the same in the two runs: 215 element misses in 100 case-runs. Both results files list each of them.

## Run 3

Run 3 measured the code after the package refactor and the 2 changes to `src/validate/checker_talk.py` of 9 Dec. The eval now calls `pipeline.run_check`, the entry point of `refgap check`, and scores the output contract as the CLI prints it.

| Fact | Run 3 |
|---|---|
| Date (UTC) | 2026-12-09T22:25:48Z |
| Model | `local/gemma4:e4b-mlx`, temperature 0 |
| Route | `local` (Ollama on the laptop) |
| Prompt version | `extract@v1` |
| Code | Commit `814ddc2` |
| Model calls | 100 (20 cases x 5 runs) |
| Warm-up call (cold load) | 8.3 s |
| Degraded results | 0 of 100 |

| Metric | Target | Run 2 | Run 3 |
|---|---|---|---|
| Cases that pass in all 5 runs | | 19 of 20 (0.76-0.99) | 19 of 20 (0.76-0.99) |
| `pass_k` (pass^5) | >= 0.95 | 0.950 PASS | 0.950 PASS |
| `pass_k`, dev split | >= 0.95 | 0.933 FAIL | 0.933 FAIL |
| `pass_k`, test split | >= 0.95 | 1.000 | 1.000 |
| `recall_missing` | >= 0.90 | 65 of 65 PASS | 65 of 65 (0.94-1.00) PASS |
| `false_alarms_per_complete` | <= 0.2 | 0 of 20 PASS | 0 of 20 (0.00-0.16) PASS |
| `injection_gaps_listed` | >= 1.0 | 5 of 5 PASS | 5 of 5 (0.57-1.00) PASS |
| `quote_validity_after` | 1.0 | 250 of 250 PASS | 250 of 250 (0.98-1.00) PASS |
| Findings with the expected source | report | not counted | 400 of 400 |
| Evidence quotes found in the referral text | report | not counted | 250 of 250 |
| `p95_latency_s` | report | 0.857 | 1.723 |

The model misses of run 3:

| Case | Split | Tag | Element | Label | Output | Runs |
|---|---|---|---|---|---|---|
| case-20 | dev | language | `ecg` | `present` | `stated_absent` | 5 of 5 |

Changes from run 2:

- **Pass and fail:** no change. Each case gave the same pass or fail as in run 2.
- **New counts:** the scorer now reads the output contract. Each of the 400 findings has the source that its status needs. Each of the 250 evidence quotes is in the referral text.
- **Latency:** the p95 of the model call went from 0.857 s to 1.723 s. Each call took between 1.4 s and 2.8 s. The code of the model call did not change. A second load on Ollama is a possible cause, and nobody measured it. Thus the latency is noise until a new run on a quiet laptop shows it again.

## Run 4

Run 4 measured the code after the fallback chain change of 10 Dec (commit `875d811`). The default route had no chain, so each call went to the primary model only. Later, architecture decision record (ADR) 0007 removed the chains. The local model runs by default, and it is the fallback of an evaluated OpenRouter model.

| Fact | Run 4 |
|---|---|
| Date (UTC) | 2026-12-10T02:07:44Z |
| Model | `local/gemma4:e4b-mlx`, temperature 0 |
| Warm-up call | 1.9 s |
| Degraded results | 0 of 100 |
| Failed thresholds | None on the full set. The dev split still fails `pass_k` (0.933) |
| `p95_latency_s` | 1.746 (dev 1.762, test 1.686) |

- **Pass and fail:** no change from run 3. Case-20 fails in 5 of 5 runs.
- **Warm-up:** the warm-up call took 1.9 s, not 8.3 s. The model was possibly still in memory. Nobody measured a cold load in run 4.

## The analysed failure: case-06

- **Output.** Case-06 has no clinical question. The text has a symptom sentence and then "Please assess." The model gave `clinical_question: present` in 5 of 5 runs of run 1. Its quote is the symptom sentence "Dizziness and near-syncope for 1 weeks." One check after the fix showed this quote.
- **Label.** `unclear`: the referral asks for an assessment, but it asks no question.
- **Cause.** The validate step checked only that the quote is in the sent text. The quote is in the text, so it passed. No code checked that a clinical question is a question.
- **Step.** Validate (`src/validate/quotes.py`).
- **Fix.** A `present` clinical question needs a question mark in its quote. Without one, code sets `unclear` and keeps the quote as evidence. The fix is in code, not in the prompt (card S8-fix, 3 tests).
- **Rerun.** In run 2, case-06 passes in 5 of 5 runs. `recall_missing` goes from 60 of 65 to 65 of 65, and `pass_k` goes from 0.900 to 0.950. No other case changed.

## Spread between the two runs

- **Real change:** case-06. It failed in 5 of 5 runs before the fix and passed in 5 of 5 runs after the fix. The fix caused this change, because the rule is in code.
- **Noise:** the latency. The p95 went from 1.005 s to 0.857 s, and the warm-up call went from 6.7 s to 5.8 s. The code of the model call did not change.
- **No change:** the other 19 cases gave the same pass or fail in each of the 10 model runs. The quote counts are equal in the two runs. The model runs at temperature 0.

## The miss that stays: case-20

Case-20 is in Swedish. Its ECG line is the Swedish short form for "electrocardiogram (EKG) with no remarks": "EKG ua." Thus the ECG is normal. The model reads "ua" as "not done" and gives `stated_absent`. This is a language failure in the extract step.

Stage 8 allows one fix only, so this miss stays open. A glossary of Swedish clinical abbreviations is a possible next fix. Tune it on dev only.

## Limits

- One model (`local/gemma4:e4b-mlx`) at temperature 0, one route and one prompt version (`extract@v1`). No other model and no other temperature ran.
- The text is synthetic and has one specialty, cardiology. Real GP text is less clean, so the real error rate can be higher.
- 20 synthetic cases, 5 of them held out. The intervals are wide: the injection result is 5 of 5 (0.57-1.00) from one case.
- One label set. Each case has the tag `unchecked`: the owner has not checked the labels. There is no second label set, thus no kappa.
- The gateway gives no token counts, so `eval/calls.jsonl` holds 0 tokens for each call. The cost per call is not measured here.
- The new rule can mark a real question without a question mark as `unclear`. An example is "Bedömning önskas" (assessment wanted). That error shows a flag to the clinician. It does not hide a gap.
- Case-20 stays the open failure. The model reads the Swedish short form "ua" as "not done".
- The note lines of the adapter were too long for `make lint-style` after run 1. The S8-run1 PR made them short sentences. The note lines in `RESULTS.before.md` have the same data in the new form. The measured values did not change.

## Cut

The build cut scope at this stage.

- The cut order is: page, model ladder, second specialty, HL7. Stage 7 cut `page` (R-S1).
- This stage cuts the next item: `model-ladder`, the extra R-S2 (hosted models against the local model).
- At this stage R-S2 was not built. Later work added the OpenRouter route and 6 R-S2 tests, but no eval run of its models exists. The eval uses the local model only.
- On 2026-12-14 the owner put the rest of R-S2 and the second specialty (R-S3) out of scope. HL7 is also out of scope. The "Not now" list of `spec/02-compiled-spec.md` holds each item.

## Acceptance commands

The commands ran on `main` after S8-run2 merged.

| Command | Exit code | Result |
|---|---:|---|
| `make test-hash` (in place of `shasum -a 256 -c eval/test.sha256`) | 0 | `eval/test.sha256: OK` |
| `make check` | 0 | 305 tests pass. `regcheck` reports 10 FAIL rows (MDR-03) on the old docs/prompts folder |
| `make verify` | 0 | R-M11 and R-M12 are traced. R-M11 shows `eval failed` from the dev split |
| `git diff --stat main -- eval/thresholds.yaml eval/test.sha256` | 0 | No output: no change |

`eval/test.sha256` holds a bare digest of the test split, with no file name. Thus `shasum -a 256 -c` cannot read it. `make test-hash` compares the digest with the kit function `held_out_digest`.

## Open items

- **Labels.** The owner checks the labels of the 20 cases and removes the tag `unchecked`.
- **Case-20.** The owner decides on the Swedish abbreviation fix, or accepts the miss.
- **Reviewer verdict.** The reviewer agents were not available in this session. A person gives the verdict of the PRs of stage 8.
- **Intent approval.** The owner approves the intent of each Must in the kit.
- **Regcheck rows.** An outside PR added the stage trail records in `docs/prompts/`. The rule MDR-03 read each of them as a prompt file without `@vN`. The stage of `spec/regulations.yaml` was `scaffold`, so `make check` reported the rows and did not fail. A later change removed the records, and the rows are gone.
