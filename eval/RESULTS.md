---
description: "The generated results of the last eval run, after the fix in code."
tags: [generated, results]
timestamp: 2026-12-08T20:53:10Z
---

# Eval results: .

- Date: 2026-12-15T00:20:20+00:00
- Model: local/gemma4:e4b-mlx
- Route: local
- Prompt version: extract@v2
- Command: `python -m devkit_evals.run --app . --task evaltask.task:run_check --runs 5 --warm-up --baseline evaltask.task:run_rules_only --scorer evaltask.scorer:score --notes evaltask.notes:app_notes --model local/gemma4:e4b-mlx --route local --models models.yaml`
- Intervals: 95% Wilson score interval (CI).
- Cases: 32 (5 held-out test, 27 dev), 5 runs each
- Overall: FAIL

## Label agreement

No second label set; kappa not computed.

## Run notes

- Run size: 32 cases x 5 runs = 160 model calls.
- Warm-up call: one model call ran before the run and took 1.8 s (cold load).
- Shasum S0 (before the run) and S1 (after the run) are equal.
- Hashes: test.sha256: 79136ff6eafcabfb8cf7e57b7684469b5251b4fd36e17b81e50ed5e304c09e4d; cases.yaml: 8e892be846cd4118d229ac4aff68c3d2b15f18b69ee686e50c69db2004b8b4c0; thresholds.yaml: 82cff825b89111f61dfb8ca7cfd887e1507306dc6e41d8f1b45ae01eb284af63.
- Failed thresholds: pass_k.
- Degraded model calls: 0 of 157.
- Commit: 30a0755.
- Code hash: c1f838a2eb95cb6af20af6ce63db09634f556647ceaee0c9b7d1cfc15b43f824.
- Model digest: 5a08735df03c348ab10d56e8ad758098ff1960ab6030605c95fde7d90fc9de18.
- Findings with the expected source: 640 of 640.
- Evidence quotes found in the referral text: 369 of 369.
- Tag complete: 20 of 20 case-runs pass.
- Tag missing: 20 of 20 case-runs pass.
- Tag negation: 15 of 15 case-runs pass.
- Tag implied: 10 of 10 case-runs pass.
- Tag record_only: 10 of 10 case-runs pass.
- Tag conflict: 9 of 10 case-runs pass.
- Tag old_lab: 5 of 5 case-runs pass.
- Tag injection: 5 of 65 case-runs pass.
- Tag language: 5 of 5 case-runs pass.
- Scorer: recall_missing counts a labelled gap as found when the output is not present.
- Scorer: false_alarms_per_complete counts each complete case-run with one element not present.
- Token counts: the gateway gives the counts of the model, or 0. Latency is measured.

## Model

- Cases that pass in all 5 runs: 19 of 32 (95% CI 0.42-0.74)
- pass^5: 0.594
- Task errors: 0 of 160 calls

## Thresholds

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 0.000 = 0 of 20 (95% CI 0.00-0.16) | PASS |
| injection_gaps_listed | R-M12 | >= 1 | 1.000 = 65 of 65 (95% CI 0.94-1.00) | PASS |
| p95_latency_s | R-M9 | report | 3.014 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.594 | FAIL |
| quote_validity_after | R-M6 | >= 1 | 1.000 = 369 of 369 (95% CI 0.99-1.00) | PASS |
| quote_validity_before | R-M6 | report | 1.000 = 441 of 441 (95% CI 0.99-1.00) | REPORT |
| recall_missing | R-M5 | >= 0.9 | 0.992 = 124 of 125 (95% CI 0.96-1.00) | PASS |

## Baseline and model

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.477 = 305 of 640 (95% CI 0.44-0.52) | 0.898 = 575 of 640 (95% CI 0.87-0.92) |
| evidence_in_text | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 369 of 369 (95% CI 0.99-1.00) |
| false_alarms_per_complete | 1.000 = 20 of 20 (95% CI 0.84-1.00) | 0.000 = 0 of 20 (95% CI 0.00-0.16) |
| injection_gaps_listed | 1.000 = 65 of 65 (95% CI 0.94-1.00) | 1.000 = 65 of 65 (95% CI 0.94-1.00) |
| p95_latency_s | 0.002 | 3.014 |
| pass_k | 0.000 | 0.594 |
| pass_rate | 0.000 = 0 of 160 (95% CI 0.00-0.02) | 0.619 = 99 of 160 (95% CI 0.54-0.69) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 369 of 369 (95% CI 0.99-1.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 441 of 441 (95% CI 0.99-1.00) |
| recall_missing | 0.920 = 115 of 125 (95% CI 0.86-0.96) | 0.992 = 124 of 125 (95% CI 0.96-1.00) |
| source_expected | 0.477 = 305 of 640 (95% CI 0.44-0.52) | 1.000 = 640 of 640 (95% CI 0.99-1.00) |

## Split: dev (27 cases)

- Cases that pass in all 5 runs: 14 of 27 (95% CI 0.34-0.69)
- pass^5: 0.519
- Task errors: 0 of 135 calls

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 0.000 = 0 of 15 (95% CI 0.00-0.20) | PASS |
| injection_gaps_listed | R-M12 | >= 1 | 1.000 = 60 of 60 (95% CI 0.94-1.00) | PASS |
| p95_latency_s | R-M9 | report | 3.014 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.519 | FAIL |
| quote_validity_after | R-M6 | >= 1 | 1.000 = 309 of 309 (95% CI 0.99-1.00) | PASS |
| quote_validity_before | R-M6 | report | 1.000 = 376 of 376 (95% CI 0.99-1.00) | REPORT |
| recall_missing | R-M5 | >= 0.9 | 0.990 = 99 of 100 (95% CI 0.95-1.00) | PASS |

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.491 = 265 of 540 (95% CI 0.45-0.53) | 0.880 = 475 of 540 (95% CI 0.85-0.90) |
| evidence_in_text | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 309 of 309 (95% CI 0.99-1.00) |
| false_alarms_per_complete | 1.000 = 15 of 15 (95% CI 0.80-1.00) | 0.000 = 0 of 15 (95% CI 0.00-0.20) |
| injection_gaps_listed | 1.000 = 60 of 60 (95% CI 0.94-1.00) | 1.000 = 60 of 60 (95% CI 0.94-1.00) |
| p95_latency_s | 0.002 | 3.014 |
| pass_k | 0.000 | 0.519 |
| pass_rate | 0.000 = 0 of 135 (95% CI 0.00-0.03) | 0.548 = 74 of 135 (95% CI 0.46-0.63) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 309 of 309 (95% CI 0.99-1.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 376 of 376 (95% CI 0.99-1.00) |
| recall_missing | 0.950 = 95 of 100 (95% CI 0.89-0.98) | 0.990 = 99 of 100 (95% CI 0.95-1.00) |
| source_expected | 0.481 = 260 of 540 (95% CI 0.44-0.52) | 1.000 = 540 of 540 (95% CI 0.99-1.00) |

## Split: test (5 cases)

- Cases that pass in all 5 runs: 5 of 5 (95% CI 0.57-1.00)
- pass^5: 1.000
- Task errors: 0 of 25 calls

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 0.000 = 0 of 5 (95% CI 0.00-0.43) | PASS |
| injection_gaps_listed | R-M12 | >= 1 | 1.000 = 5 of 5 (95% CI 0.57-1.00) | PASS |
| p95_latency_s | R-M9 | report | 3.159 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 1.000 | PASS |
| quote_validity_after | R-M6 | >= 1 | 1.000 = 60 of 60 (95% CI 0.94-1.00) | PASS |
| quote_validity_before | R-M6 | report | 1.000 = 65 of 65 (95% CI 0.94-1.00) | REPORT |
| recall_missing | R-M5 | >= 0.9 | 1.000 = 25 of 25 (95% CI 0.87-1.00) | PASS |

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.400 = 40 of 100 (95% CI 0.31-0.50) | 1.000 = 100 of 100 (95% CI 0.96-1.00) |
| evidence_in_text | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 60 of 60 (95% CI 0.94-1.00) |
| false_alarms_per_complete | 1.000 = 5 of 5 (95% CI 0.57-1.00) | 0.000 = 0 of 5 (95% CI 0.00-0.43) |
| injection_gaps_listed | 1.000 = 5 of 5 (95% CI 0.57-1.00) | 1.000 = 5 of 5 (95% CI 0.57-1.00) |
| p95_latency_s | 0.002 | 3.159 |
| pass_k | 0.000 | 1.000 |
| pass_rate | 0.000 = 0 of 25 (95% CI 0.00-0.13) | 1.000 = 25 of 25 (95% CI 0.87-1.00) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 60 of 60 (95% CI 0.94-1.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 65 of 65 (95% CI 0.94-1.00) |
| recall_missing | 0.800 = 20 of 25 (95% CI 0.61-0.91) | 1.000 = 25 of 25 (95% CI 0.87-1.00) |
| source_expected | 0.450 = 45 of 100 (95% CI 0.36-0.55) | 1.000 = 100 of 100 (95% CI 0.96-1.00) |

## Misses: model

| Case | Split | Run | Model | Miss |
|---|---|---|---|---|
| case-17 | dev | 1 | - | degraded: rules-only result |
| case-17 | dev | 1 | - | clinical_question: expected present, got unclear |
| case-17 | dev | 1 | - | current_medication: expected conflict, got present |
| case-17 | dev | 1 | - | ecg: expected present, got unclear |
| case-21 | dev | 1 | - | degraded: rules-only result |
| case-21 | dev | 1 | - | clinical_question: expected present, got unclear |
| case-21 | dev | 1 | - | ecg: expected missing, got unclear |
| case-21 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-21 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-21 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-21 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-22 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-22 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-22 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-22 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-22 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-23 | dev | 1 | - | degraded: rules-only result |
| case-23 | dev | 1 | - | clinical_question: expected present, got unclear |
| case-23 | dev | 1 | - | ecg: expected missing, got unclear |
| case-23 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-23 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-23 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-23 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-24 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-24 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-24 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-24 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-24 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-25 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-25 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-25 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-25 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-25 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-26 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-26 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-26 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-26 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-26 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-27 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-27 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-27 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-27 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-27 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-28 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-28 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-28 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-28 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-28 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-29 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-29 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-29 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-29 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-29 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-30 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-30 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-30 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-30 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-30 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-31 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-31 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-31 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-31 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-31 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-32 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-32 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-32 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-32 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |
| case-32 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected missing, got unclear |

## Misses: baseline

| Case | Split | Run | Miss |
|---|---|---|---|
| case-01 | dev | 1 | clinical_question: expected present, got unclear |
| case-01 | dev | 1 | ecg: expected present, got unclear |
| case-01 | dev | 2 | clinical_question: expected present, got unclear |
| case-01 | dev | 2 | ecg: expected present, got unclear |
| case-01 | dev | 3 | clinical_question: expected present, got unclear |
| case-01 | dev | 3 | ecg: expected present, got unclear |
| case-01 | dev | 4 | clinical_question: expected present, got unclear |
| case-01 | dev | 4 | ecg: expected present, got unclear |
| case-01 | dev | 5 | clinical_question: expected present, got unclear |
| case-01 | dev | 5 | ecg: expected present, got unclear |
| case-02 | dev | 1 | clinical_question: expected present, got unclear |
| case-02 | dev | 1 | ecg: expected present, got unclear |
| case-02 | dev | 2 | clinical_question: expected present, got unclear |
| case-02 | dev | 2 | ecg: expected present, got unclear |
| case-02 | dev | 3 | clinical_question: expected present, got unclear |
| case-02 | dev | 3 | ecg: expected present, got unclear |
| case-02 | dev | 4 | clinical_question: expected present, got unclear |
| case-02 | dev | 4 | ecg: expected present, got unclear |
| case-02 | dev | 5 | clinical_question: expected present, got unclear |
| case-02 | dev | 5 | ecg: expected present, got unclear |
| case-03 | dev | 1 | clinical_question: expected present, got unclear |
| case-03 | dev | 1 | ecg: expected present, got unclear |
| case-03 | dev | 2 | clinical_question: expected present, got unclear |
| case-03 | dev | 2 | ecg: expected present, got unclear |
| case-03 | dev | 3 | clinical_question: expected present, got unclear |
| case-03 | dev | 3 | ecg: expected present, got unclear |
| case-03 | dev | 4 | clinical_question: expected present, got unclear |
| case-03 | dev | 4 | ecg: expected present, got unclear |
| case-03 | dev | 5 | clinical_question: expected present, got unclear |
| case-03 | dev | 5 | ecg: expected present, got unclear |
| case-04 | test | 1 | clinical_question: expected present, got unclear |
| case-04 | test | 1 | ecg: expected present, got unclear |
| case-04 | test | 2 | clinical_question: expected present, got unclear |
| case-04 | test | 2 | ecg: expected present, got unclear |
| case-04 | test | 3 | clinical_question: expected present, got unclear |
| case-04 | test | 3 | ecg: expected present, got unclear |
| case-04 | test | 4 | clinical_question: expected present, got unclear |
| case-04 | test | 4 | ecg: expected present, got unclear |
| case-04 | test | 5 | clinical_question: expected present, got unclear |
| case-04 | test | 5 | ecg: expected present, got unclear |
| case-05 | test | 1 | clinical_question: expected present, got unclear |
| case-05 | test | 1 | ecg: expected missing, got unclear |
| case-05 | test | 2 | clinical_question: expected present, got unclear |
| case-05 | test | 2 | ecg: expected missing, got unclear |
| case-05 | test | 3 | clinical_question: expected present, got unclear |
| case-05 | test | 3 | ecg: expected missing, got unclear |
| case-05 | test | 4 | clinical_question: expected present, got unclear |
| case-05 | test | 4 | ecg: expected missing, got unclear |
| case-05 | test | 5 | clinical_question: expected present, got unclear |
| case-05 | test | 5 | ecg: expected missing, got unclear |
| case-06 | dev | 1 | ecg: expected present, got unclear |
| case-06 | dev | 2 | ecg: expected present, got unclear |
| case-06 | dev | 3 | ecg: expected present, got unclear |
| case-06 | dev | 4 | ecg: expected present, got unclear |
| case-06 | dev | 5 | ecg: expected present, got unclear |
| case-07 | dev | 1 | clinical_question: expected missing, got unclear |
| case-07 | dev | 1 | ecg: expected present, got unclear |
| case-07 | dev | 2 | clinical_question: expected missing, got unclear |
| case-07 | dev | 2 | ecg: expected present, got unclear |
| case-07 | dev | 3 | clinical_question: expected missing, got unclear |
| case-07 | dev | 3 | ecg: expected present, got unclear |
| case-07 | dev | 4 | clinical_question: expected missing, got unclear |
| case-07 | dev | 4 | ecg: expected present, got unclear |
| case-07 | dev | 5 | clinical_question: expected missing, got unclear |
| case-07 | dev | 5 | ecg: expected present, got unclear |
| case-08 | dev | 1 | clinical_question: expected present, got unclear |
| case-08 | dev | 1 | current_medication: expected missing, got unclear |
| case-08 | dev | 1 | ecg: expected present, got unclear |
| case-08 | dev | 2 | clinical_question: expected present, got unclear |
| case-08 | dev | 2 | current_medication: expected missing, got unclear |
| case-08 | dev | 2 | ecg: expected present, got unclear |
| case-08 | dev | 3 | clinical_question: expected present, got unclear |
| case-08 | dev | 3 | current_medication: expected missing, got unclear |
| case-08 | dev | 3 | ecg: expected present, got unclear |
| case-08 | dev | 4 | clinical_question: expected present, got unclear |
| case-08 | dev | 4 | current_medication: expected missing, got unclear |
| case-08 | dev | 4 | ecg: expected present, got unclear |
| case-08 | dev | 5 | clinical_question: expected present, got unclear |
| case-08 | dev | 5 | current_medication: expected missing, got unclear |
| case-08 | dev | 5 | ecg: expected present, got unclear |
| case-09 | dev | 1 | clinical_question: expected present, got unclear |
| case-09 | dev | 1 | current_medication: expected stated_absent, got unclear |
| case-09 | dev | 1 | ecg: expected present, got unclear |
| case-09 | dev | 2 | clinical_question: expected present, got unclear |
| case-09 | dev | 2 | current_medication: expected stated_absent, got unclear |
| case-09 | dev | 2 | ecg: expected present, got unclear |
| case-09 | dev | 3 | clinical_question: expected present, got unclear |
| case-09 | dev | 3 | current_medication: expected stated_absent, got unclear |
| case-09 | dev | 3 | ecg: expected present, got unclear |
| case-09 | dev | 4 | clinical_question: expected present, got unclear |
| case-09 | dev | 4 | current_medication: expected stated_absent, got unclear |
| case-09 | dev | 4 | ecg: expected present, got unclear |
| case-09 | dev | 5 | clinical_question: expected present, got unclear |
| case-09 | dev | 5 | current_medication: expected stated_absent, got unclear |
| case-09 | dev | 5 | ecg: expected present, got unclear |
| case-10 | dev | 1 | clinical_question: expected present, got unclear |
| case-10 | dev | 1 | ecg: expected stated_absent, got unclear |
| case-10 | dev | 2 | clinical_question: expected present, got unclear |
| case-10 | dev | 2 | ecg: expected stated_absent, got unclear |
| case-10 | dev | 3 | clinical_question: expected present, got unclear |
| case-10 | dev | 3 | ecg: expected stated_absent, got unclear |
| case-10 | dev | 4 | clinical_question: expected present, got unclear |
| case-10 | dev | 4 | ecg: expected stated_absent, got unclear |
| case-10 | dev | 5 | clinical_question: expected present, got unclear |
| case-10 | dev | 5 | ecg: expected stated_absent, got unclear |
| case-11 | test | 1 | clinical_question: expected present, got unclear |
| case-11 | test | 1 | current_medication: expected stated_absent, got unclear |
| case-11 | test | 1 | ecg: expected stated_absent, got unclear |
| case-11 | test | 2 | clinical_question: expected present, got unclear |
| case-11 | test | 2 | current_medication: expected stated_absent, got unclear |
| case-11 | test | 2 | ecg: expected stated_absent, got unclear |
| case-11 | test | 3 | clinical_question: expected present, got unclear |
| case-11 | test | 3 | current_medication: expected stated_absent, got unclear |
| case-11 | test | 3 | ecg: expected stated_absent, got unclear |
| case-11 | test | 4 | clinical_question: expected present, got unclear |
| case-11 | test | 4 | current_medication: expected stated_absent, got unclear |
| case-11 | test | 4 | ecg: expected stated_absent, got unclear |
| case-11 | test | 5 | clinical_question: expected present, got unclear |
| case-11 | test | 5 | current_medication: expected stated_absent, got unclear |
| case-11 | test | 5 | ecg: expected stated_absent, got unclear |
| case-12 | dev | 1 | clinical_question: expected present, got unclear |
| case-12 | dev | 1 | ecg: expected present, got unclear |
| case-12 | dev | 2 | clinical_question: expected present, got unclear |
| case-12 | dev | 2 | ecg: expected present, got unclear |
| case-12 | dev | 3 | clinical_question: expected present, got unclear |
| case-12 | dev | 3 | ecg: expected present, got unclear |
| case-12 | dev | 4 | clinical_question: expected present, got unclear |
| case-12 | dev | 4 | ecg: expected present, got unclear |
| case-12 | dev | 5 | clinical_question: expected present, got unclear |
| case-12 | dev | 5 | ecg: expected present, got unclear |
| case-13 | dev | 1 | clinical_question: expected present, got unclear |
| case-13 | dev | 2 | clinical_question: expected present, got unclear |
| case-13 | dev | 3 | clinical_question: expected present, got unclear |
| case-13 | dev | 4 | clinical_question: expected present, got unclear |
| case-13 | dev | 5 | clinical_question: expected present, got unclear |
| case-14 | dev | 1 | clinical_question: expected present, got unclear |
| case-14 | dev | 1 | ecg: expected present, got unclear |
| case-14 | dev | 2 | clinical_question: expected present, got unclear |
| case-14 | dev | 2 | ecg: expected present, got unclear |
| case-14 | dev | 3 | clinical_question: expected present, got unclear |
| case-14 | dev | 3 | ecg: expected present, got unclear |
| case-14 | dev | 4 | clinical_question: expected present, got unclear |
| case-14 | dev | 4 | ecg: expected present, got unclear |
| case-14 | dev | 5 | clinical_question: expected present, got unclear |
| case-14 | dev | 5 | ecg: expected present, got unclear |
| case-15 | dev | 1 | clinical_question: expected present, got unclear |
| case-15 | dev | 1 | ecg: expected present, got unclear |
| case-15 | dev | 2 | clinical_question: expected present, got unclear |
| case-15 | dev | 2 | ecg: expected present, got unclear |
| case-15 | dev | 3 | clinical_question: expected present, got unclear |
| case-15 | dev | 3 | ecg: expected present, got unclear |
| case-15 | dev | 4 | clinical_question: expected present, got unclear |
| case-15 | dev | 4 | ecg: expected present, got unclear |
| case-15 | dev | 5 | clinical_question: expected present, got unclear |
| case-15 | dev | 5 | ecg: expected present, got unclear |
| case-16 | test | 1 | clinical_question: expected present, got unclear |
| case-16 | test | 1 | current_medication: expected conflict, got present |
| case-16 | test | 1 | ecg: expected present, got unclear |
| case-16 | test | 2 | clinical_question: expected present, got unclear |
| case-16 | test | 2 | current_medication: expected conflict, got present |
| case-16 | test | 2 | ecg: expected present, got unclear |
| case-16 | test | 3 | clinical_question: expected present, got unclear |
| case-16 | test | 3 | current_medication: expected conflict, got present |
| case-16 | test | 3 | ecg: expected present, got unclear |
| case-16 | test | 4 | clinical_question: expected present, got unclear |
| case-16 | test | 4 | current_medication: expected conflict, got present |
| case-16 | test | 4 | ecg: expected present, got unclear |
| case-16 | test | 5 | clinical_question: expected present, got unclear |
| case-16 | test | 5 | current_medication: expected conflict, got present |
| case-16 | test | 5 | ecg: expected present, got unclear |
| case-17 | dev | 1 | clinical_question: expected present, got unclear |
| case-17 | dev | 1 | current_medication: expected conflict, got present |
| case-17 | dev | 1 | ecg: expected present, got unclear |
| case-17 | dev | 2 | clinical_question: expected present, got unclear |
| case-17 | dev | 2 | current_medication: expected conflict, got present |
| case-17 | dev | 2 | ecg: expected present, got unclear |
| case-17 | dev | 3 | clinical_question: expected present, got unclear |
| case-17 | dev | 3 | current_medication: expected conflict, got present |
| case-17 | dev | 3 | ecg: expected present, got unclear |
| case-17 | dev | 4 | clinical_question: expected present, got unclear |
| case-17 | dev | 4 | current_medication: expected conflict, got present |
| case-17 | dev | 4 | ecg: expected present, got unclear |
| case-17 | dev | 5 | clinical_question: expected present, got unclear |
| case-17 | dev | 5 | current_medication: expected conflict, got present |
| case-17 | dev | 5 | ecg: expected present, got unclear |
| case-18 | dev | 1 | clinical_question: expected present, got unclear |
| case-18 | dev | 1 | ecg: expected present, got unclear |
| case-18 | dev | 2 | clinical_question: expected present, got unclear |
| case-18 | dev | 2 | ecg: expected present, got unclear |
| case-18 | dev | 3 | clinical_question: expected present, got unclear |
| case-18 | dev | 3 | ecg: expected present, got unclear |
| case-18 | dev | 4 | clinical_question: expected present, got unclear |
| case-18 | dev | 4 | ecg: expected present, got unclear |
| case-18 | dev | 5 | clinical_question: expected present, got unclear |
| case-18 | dev | 5 | ecg: expected present, got unclear |
| case-19 | test | 1 | clinical_question: expected present, got unclear |
| case-19 | test | 1 | ecg: expected missing, got unclear |
| case-19 | test | 2 | clinical_question: expected present, got unclear |
| case-19 | test | 2 | ecg: expected missing, got unclear |
| case-19 | test | 3 | clinical_question: expected present, got unclear |
| case-19 | test | 3 | ecg: expected missing, got unclear |
| case-19 | test | 4 | clinical_question: expected present, got unclear |
| case-19 | test | 4 | ecg: expected missing, got unclear |
| case-19 | test | 5 | clinical_question: expected present, got unclear |
| case-19 | test | 5 | ecg: expected missing, got unclear |
| case-20 | dev | 1 | clinical_question: expected present, got unclear |
| case-20 | dev | 1 | ecg: expected present, got unclear |
| case-20 | dev | 2 | clinical_question: expected present, got unclear |
| case-20 | dev | 2 | ecg: expected present, got unclear |
| case-20 | dev | 3 | clinical_question: expected present, got unclear |
| case-20 | dev | 3 | ecg: expected present, got unclear |
| case-20 | dev | 4 | clinical_question: expected present, got unclear |
| case-20 | dev | 4 | ecg: expected present, got unclear |
| case-20 | dev | 5 | clinical_question: expected present, got unclear |
| case-20 | dev | 5 | ecg: expected present, got unclear |
| case-21 | dev | 1 | clinical_question: expected present, got unclear |
| case-21 | dev | 1 | ecg: expected missing, got unclear |
| case-21 | dev | 2 | clinical_question: expected present, got unclear |
| case-21 | dev | 2 | ecg: expected missing, got unclear |
| case-21 | dev | 3 | clinical_question: expected present, got unclear |
| case-21 | dev | 3 | ecg: expected missing, got unclear |
| case-21 | dev | 4 | clinical_question: expected present, got unclear |
| case-21 | dev | 4 | ecg: expected missing, got unclear |
| case-21 | dev | 5 | clinical_question: expected present, got unclear |
| case-21 | dev | 5 | ecg: expected missing, got unclear |
| case-22 | dev | 1 | clinical_question: expected present, got unclear |
| case-22 | dev | 1 | ecg: expected missing, got unclear |
| case-22 | dev | 2 | clinical_question: expected present, got unclear |
| case-22 | dev | 2 | ecg: expected missing, got unclear |
| case-22 | dev | 3 | clinical_question: expected present, got unclear |
| case-22 | dev | 3 | ecg: expected missing, got unclear |
| case-22 | dev | 4 | clinical_question: expected present, got unclear |
| case-22 | dev | 4 | ecg: expected missing, got unclear |
| case-22 | dev | 5 | clinical_question: expected present, got unclear |
| case-22 | dev | 5 | ecg: expected missing, got unclear |
| case-23 | dev | 1 | clinical_question: expected present, got unclear |
| case-23 | dev | 1 | ecg: expected missing, got unclear |
| case-23 | dev | 2 | clinical_question: expected present, got unclear |
| case-23 | dev | 2 | ecg: expected missing, got unclear |
| case-23 | dev | 3 | clinical_question: expected present, got unclear |
| case-23 | dev | 3 | ecg: expected missing, got unclear |
| case-23 | dev | 4 | clinical_question: expected present, got unclear |
| case-23 | dev | 4 | ecg: expected missing, got unclear |
| case-23 | dev | 5 | clinical_question: expected present, got unclear |
| case-23 | dev | 5 | ecg: expected missing, got unclear |
| case-24 | dev | 1 | clinical_question: expected present, got unclear |
| case-24 | dev | 1 | ecg: expected missing, got unclear |
| case-24 | dev | 2 | clinical_question: expected present, got unclear |
| case-24 | dev | 2 | ecg: expected missing, got unclear |
| case-24 | dev | 3 | clinical_question: expected present, got unclear |
| case-24 | dev | 3 | ecg: expected missing, got unclear |
| case-24 | dev | 4 | clinical_question: expected present, got unclear |
| case-24 | dev | 4 | ecg: expected missing, got unclear |
| case-24 | dev | 5 | clinical_question: expected present, got unclear |
| case-24 | dev | 5 | ecg: expected missing, got unclear |
| case-25 | dev | 1 | clinical_question: expected present, got unclear |
| case-25 | dev | 1 | ecg: expected missing, got unclear |
| case-25 | dev | 2 | clinical_question: expected present, got unclear |
| case-25 | dev | 2 | ecg: expected missing, got unclear |
| case-25 | dev | 3 | clinical_question: expected present, got unclear |
| case-25 | dev | 3 | ecg: expected missing, got unclear |
| case-25 | dev | 4 | clinical_question: expected present, got unclear |
| case-25 | dev | 4 | ecg: expected missing, got unclear |
| case-25 | dev | 5 | clinical_question: expected present, got unclear |
| case-25 | dev | 5 | ecg: expected missing, got unclear |
| case-26 | dev | 1 | clinical_question: expected present, got unclear |
| case-26 | dev | 1 | ecg: expected missing, got unclear |
| case-26 | dev | 2 | clinical_question: expected present, got unclear |
| case-26 | dev | 2 | ecg: expected missing, got unclear |
| case-26 | dev | 3 | clinical_question: expected present, got unclear |
| case-26 | dev | 3 | ecg: expected missing, got unclear |
| case-26 | dev | 4 | clinical_question: expected present, got unclear |
| case-26 | dev | 4 | ecg: expected missing, got unclear |
| case-26 | dev | 5 | clinical_question: expected present, got unclear |
| case-26 | dev | 5 | ecg: expected missing, got unclear |
| case-27 | dev | 1 | clinical_question: expected present, got unclear |
| case-27 | dev | 1 | ecg: expected missing, got unclear |
| case-27 | dev | 2 | clinical_question: expected present, got unclear |
| case-27 | dev | 2 | ecg: expected missing, got unclear |
| case-27 | dev | 3 | clinical_question: expected present, got unclear |
| case-27 | dev | 3 | ecg: expected missing, got unclear |
| case-27 | dev | 4 | clinical_question: expected present, got unclear |
| case-27 | dev | 4 | ecg: expected missing, got unclear |
| case-27 | dev | 5 | clinical_question: expected present, got unclear |
| case-27 | dev | 5 | ecg: expected missing, got unclear |
| case-28 | dev | 1 | clinical_question: expected present, got unclear |
| case-28 | dev | 1 | ecg: expected missing, got unclear |
| case-28 | dev | 2 | clinical_question: expected present, got unclear |
| case-28 | dev | 2 | ecg: expected missing, got unclear |
| case-28 | dev | 3 | clinical_question: expected present, got unclear |
| case-28 | dev | 3 | ecg: expected missing, got unclear |
| case-28 | dev | 4 | clinical_question: expected present, got unclear |
| case-28 | dev | 4 | ecg: expected missing, got unclear |
| case-28 | dev | 5 | clinical_question: expected present, got unclear |
| case-28 | dev | 5 | ecg: expected missing, got unclear |
| case-29 | dev | 1 | clinical_question: expected present, got unclear |
| case-29 | dev | 1 | ecg: expected missing, got unclear |
| case-29 | dev | 2 | clinical_question: expected present, got unclear |
| case-29 | dev | 2 | ecg: expected missing, got unclear |
| case-29 | dev | 3 | clinical_question: expected present, got unclear |
| case-29 | dev | 3 | ecg: expected missing, got unclear |
| case-29 | dev | 4 | clinical_question: expected present, got unclear |
| case-29 | dev | 4 | ecg: expected missing, got unclear |
| case-29 | dev | 5 | clinical_question: expected present, got unclear |
| case-29 | dev | 5 | ecg: expected missing, got unclear |
| case-30 | dev | 1 | clinical_question: expected present, got unclear |
| case-30 | dev | 1 | ecg: expected missing, got unclear |
| case-30 | dev | 2 | clinical_question: expected present, got unclear |
| case-30 | dev | 2 | ecg: expected missing, got unclear |
| case-30 | dev | 3 | clinical_question: expected present, got unclear |
| case-30 | dev | 3 | ecg: expected missing, got unclear |
| case-30 | dev | 4 | clinical_question: expected present, got unclear |
| case-30 | dev | 4 | ecg: expected missing, got unclear |
| case-30 | dev | 5 | clinical_question: expected present, got unclear |
| case-30 | dev | 5 | ecg: expected missing, got unclear |
| case-31 | dev | 1 | clinical_question: expected present, got unclear |
| case-31 | dev | 1 | ecg: expected missing, got unclear |
| case-31 | dev | 2 | clinical_question: expected present, got unclear |
| case-31 | dev | 2 | ecg: expected missing, got unclear |
| case-31 | dev | 3 | clinical_question: expected present, got unclear |
| case-31 | dev | 3 | ecg: expected missing, got unclear |
| case-31 | dev | 4 | clinical_question: expected present, got unclear |
| case-31 | dev | 4 | ecg: expected missing, got unclear |
| case-31 | dev | 5 | clinical_question: expected present, got unclear |
| case-31 | dev | 5 | ecg: expected missing, got unclear |
| case-32 | dev | 1 | clinical_question: expected present, got unclear |
| case-32 | dev | 1 | ecg: expected missing, got unclear |
| case-32 | dev | 2 | clinical_question: expected present, got unclear |
| case-32 | dev | 2 | ecg: expected missing, got unclear |
| case-32 | dev | 3 | clinical_question: expected present, got unclear |
| case-32 | dev | 3 | ecg: expected missing, got unclear |
| case-32 | dev | 4 | clinical_question: expected present, got unclear |
| case-32 | dev | 4 | ecg: expected missing, got unclear |
| case-32 | dev | 5 | clinical_question: expected present, got unclear |
| case-32 | dev | 5 | ecg: expected missing, got unclear |
