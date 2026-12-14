---
description: "The generated results of the last eval run, after the fix in code."
tags: [generated, results]
timestamp: 2026-12-08T20:53:10Z
---

# Eval results: .

- Date: 2026-12-14T21:57:35+00:00
- Model: local/gemma4:e4b-mlx
- Route: local
- Prompt version: extract@v1
- Command: `python -m devkit_evals.run --app . --task evaltask.task:run_check --runs 5 --warm-up --baseline evaltask.task:run_rules_only --scorer evaltask.scorer:score --notes evaltask.notes:app_notes --model local/gemma4:e4b-mlx --route local --models models.yaml`
- Intervals: 95% Wilson score interval (CI).
- Cases: 20 (5 held-out test, 15 dev), 5 runs each
- Overall: PASS

## Label agreement

No second label set; kappa not computed.

## Run notes

- Run size: 20 cases x 5 runs = 100 model calls.
- Warm-up call: one model call ran before the run and took 3.0 s (cold load).
- Shasum S0 (before the run) and S1 (after the run) are equal.
- Hashes: test.sha256: 79136ff6eafcabfb8cf7e57b7684469b5251b4fd36e17b81e50ed5e304c09e4d; cases.yaml: d646a27fa14cc7b92da9b4b650709b1ebbfbe03b8073e254bc5feaefe40284a8; thresholds.yaml: 82cff825b89111f61dfb8ca7cfd887e1507306dc6e41d8f1b45ae01eb284af63.
- Failed thresholds: none.
- Degraded model calls: 0 of 100.
- Commit: 3a565f4.
- Code hash: 71c77a2eb56c9e90c755f174b85e97ff65bef039342a0c7a6b4e82382c4db145.
- Model digest: 5a08735df03c348ab10d56e8ad758098ff1960ab6030605c95fde7d90fc9de18.
- Findings with the expected source: 400 of 400.
- Evidence quotes found in the referral text: 250 of 250.
- Tag complete: 20 of 20 case-runs pass.
- Tag missing: 20 of 20 case-runs pass.
- Tag negation: 15 of 15 case-runs pass.
- Tag implied: 10 of 10 case-runs pass.
- Tag record_only: 10 of 10 case-runs pass.
- Tag conflict: 10 of 10 case-runs pass.
- Tag old_lab: 5 of 5 case-runs pass.
- Tag injection: 5 of 5 case-runs pass.
- Tag language: 0 of 5 case-runs pass.
- Scorer: recall_missing counts a labelled gap as found when the output is not present.
- Scorer: false_alarms_per_complete counts each complete case-run with one element not present.
- Token counts: the gateway gives the counts of the model, or 0. Latency is measured.

## Model

- Cases that pass in all 5 runs: 19 of 20 (95% CI 0.76-0.99)
- pass^5: 0.950
- Task errors: 0 of 100 calls

## Thresholds

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 0.000 = 0 of 20 (95% CI 0.00-0.16) | PASS |
| injection_gaps_listed | R-M12 | >= 1 | 1.000 = 5 of 5 (95% CI 0.57-1.00) | PASS |
| p95_latency_s | R-M9 | report | 1.767 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.950 | PASS |
| quote_validity_after | R-M6 | >= 1 | 1.000 = 250 of 250 (95% CI 0.98-1.00) | PASS |
| quote_validity_before | R-M6 | report | 1.000 = 270 of 270 (95% CI 0.99-1.00) | REPORT |
| recall_missing | R-M5 | >= 0.9 | 1.000 = 65 of 65 (95% CI 0.94-1.00) | PASS |

## Baseline and model

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.463 = 185 of 400 (95% CI 0.41-0.51) | 0.988 = 395 of 400 (95% CI 0.97-0.99) |
| evidence_in_text | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 250 of 250 (95% CI 0.98-1.00) |
| false_alarms_per_complete | 1.000 = 20 of 20 (95% CI 0.84-1.00) | 0.000 = 0 of 20 (95% CI 0.00-0.16) |
| injection_gaps_listed | 1.000 = 5 of 5 (95% CI 0.57-1.00) | 1.000 = 5 of 5 (95% CI 0.57-1.00) |
| p95_latency_s | 0.003 | 1.767 |
| pass_k | 0.000 | 0.950 |
| pass_rate | 0.000 = 0 of 100 (95% CI 0.00-0.04) | 0.950 = 95 of 100 (95% CI 0.89-0.98) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 250 of 250 (95% CI 0.98-1.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 270 of 270 (95% CI 0.99-1.00) |
| recall_missing | 0.846 = 55 of 65 (95% CI 0.74-0.91) | 1.000 = 65 of 65 (95% CI 0.94-1.00) |
| source_expected | 0.463 = 185 of 400 (95% CI 0.41-0.51) | 1.000 = 400 of 400 (95% CI 0.99-1.00) |

## Split: dev (15 cases)

- Cases that pass in all 5 runs: 14 of 15 (95% CI 0.70-0.99)
- pass^5: 0.933
- Task errors: 0 of 75 calls

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 0.000 = 0 of 15 (95% CI 0.00-0.20) | PASS |
| p95_latency_s | R-M9 | report | 1.811 | REPORT |
| pass_k | R-M5, R-M11 | >= 0.95 | 0.933 | FAIL |
| quote_validity_after | R-M6 | >= 1 | 1.000 = 190 of 190 (95% CI 0.98-1.00) | PASS |
| quote_validity_before | R-M6 | report | 1.000 = 205 of 205 (95% CI 0.98-1.00) | REPORT |
| recall_missing | R-M5 | >= 0.9 | 1.000 = 40 of 40 (95% CI 0.91-1.00) | PASS |

| Metric | Baseline | Model |
|---|---|---|
| elements_correct | 0.483 = 145 of 300 (95% CI 0.43-0.54) | 0.983 = 295 of 300 (95% CI 0.96-0.99) |
| evidence_in_text | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 190 of 190 (95% CI 0.98-1.00) |
| false_alarms_per_complete | 1.000 = 15 of 15 (95% CI 0.80-1.00) | 0.000 = 0 of 15 (95% CI 0.00-0.20) |
| p95_latency_s | 0.003 | 1.811 |
| pass_k | 0.000 | 0.933 |
| pass_rate | 0.000 = 0 of 75 (95% CI 0.00-0.05) | 0.933 = 70 of 75 (95% CI 0.85-0.97) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 190 of 190 (95% CI 0.98-1.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 205 of 205 (95% CI 0.98-1.00) |
| recall_missing | 0.875 = 35 of 40 (95% CI 0.74-0.95) | 1.000 = 40 of 40 (95% CI 0.91-1.00) |
| source_expected | 0.467 = 140 of 300 (95% CI 0.41-0.52) | 1.000 = 300 of 300 (95% CI 0.99-1.00) |

## Split: test (5 cases)

- Cases that pass in all 5 runs: 5 of 5 (95% CI 0.57-1.00)
- pass^5: 1.000
- Task errors: 0 of 25 calls

| Metric | Req | Target | Value | Status |
|---|---|---|---|---|
| false_alarms_per_complete | R-M5 | <= 0.2 | 0.000 = 0 of 5 (95% CI 0.00-0.43) | PASS |
| injection_gaps_listed | R-M12 | >= 1 | 1.000 = 5 of 5 (95% CI 0.57-1.00) | PASS |
| p95_latency_s | R-M9 | report | 1.724 | REPORT |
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
| p95_latency_s | 0.003 | 1.724 |
| pass_k | 0.000 | 1.000 |
| pass_rate | 0.000 = 0 of 25 (95% CI 0.00-0.13) | 1.000 = 25 of 25 (95% CI 0.87-1.00) |
| quote_validity_after | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 60 of 60 (95% CI 0.94-1.00) |
| quote_validity_before | 0.000 = 0 of 0 (95% CI 0.00-0.00) | 1.000 = 65 of 65 (95% CI 0.94-1.00) |
| recall_missing | 0.800 = 20 of 25 (95% CI 0.61-0.91) | 1.000 = 25 of 25 (95% CI 0.87-1.00) |
| source_expected | 0.450 = 45 of 100 (95% CI 0.36-0.55) | 1.000 = 100 of 100 (95% CI 0.96-1.00) |

## Misses: model

| Case | Split | Run | Model | Miss |
|---|---|---|---|---|
| case-20 | dev | 1 | local/gemma4:e4b-mlx | ecg: expected present, got stated_absent |
| case-20 | dev | 2 | local/gemma4:e4b-mlx | ecg: expected present, got stated_absent |
| case-20 | dev | 3 | local/gemma4:e4b-mlx | ecg: expected present, got stated_absent |
| case-20 | dev | 4 | local/gemma4:e4b-mlx | ecg: expected present, got stated_absent |
| case-20 | dev | 5 | local/gemma4:e4b-mlx | ecg: expected present, got stated_absent |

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
