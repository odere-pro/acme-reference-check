---
description: "Written answers to the regulation rules that a person must review, each with file and line cites."
tags: [regulations, docs]
timestamp: 2026-12-09T23:55:00Z
---

# Regulation review answers

**Bottom line:** this file answers the rows for a person to review (REVIEW) of `make regcheck REG=all` from the code and the spec. Each answer cites `path:line#hash`, and `python -m devkit_regcheck drift --app .` marks an answer stale when a cited line changes. An answer is not a claim of compliance. The owner decided the open rows for the synthetic prototype only. QA/RA confirms each answer before real data.

| Field | Value |
|---|---|
| Reader | `devkit_regcheck`: a row `\| RULE-ID \| answer \|` with 20 characters or more gives ANSWERED |
| Drift check | `uv run python -m devkit_regcheck drift --app .` |
| Owner of the open parts | QA/RA |

## Answers from the code

| Rule | Answer | Open part |
|---|---|---|
| GDPR-08 | No output acts without a person. The CLI prints the findings and exits 0, and it has no send, reject or page path `src/cli/main.py:113#28402811`. The spec says that the check never blocks the send `spec/02-compiled-spec.md:40#4d7eb1e8`. The GP decides each finding | The EHR screen is not built. Open: a usability test of the target screen |
| AIA-02 | No action exists to confirm. The output is a list of findings only, and the contract refuses an unknown field `src/pipeline/contract.py:17#8a991758`. The red line CL-3 keeps the send with the GP `spec/03-regulations.md:90#12a0878c` | Open: the target product must keep each action behind the GP |
| OWASP-05 | Code checks each model answer. The extract step parses the reply against a closed schema `src/extract/step.py:90#cefdd942`, and the pipeline tries a bad reply again at once `src/pipeline/wiring.py:30#ff0f3a6b`. The validate step keeps a quote only when it is in the sent text and names its element `src/validate/quotes.py:85#ef02dd99`. A quote in a sentence to the checker gives `missing` (ADR 0023) `src/validate/quotes.py:87#d92c2b75`. A `present` question needs a question mark `src/validate/quotes.py:93#81f41418` | None for the prototype |
| OWASP-06 | The call count is limited: 3 tries for each model `models.yaml:68#1fdcc706` and at most 2 models for each check, thus 6 calls, inside one deadline of 10 s `src/gateway/door.py:17#57b7338a`. The input size is not limited: no code checks the length of the referral text | Open: a size limit on the referral text |
| MDR-04 | The check gives no diagnosis, test, urgency or treatment, so a finding does not show a device fault. The spec routes the intended purpose and the MDR status to QA/RA `spec/02-compiled-spec.md:63#dc2c64f9` | Open: no route from a suspected device fault to QA/RA exists |
| MDR-05 | Each of the 4 hazards has a test or an eval case. Missed gap: the recall threshold `eval/thresholds.yaml:5#5ed66fdc`. False alarm: the false-alarm threshold `eval/thresholds.yaml:8#abbca34b`. Invented evidence: the quote threshold `eval/thresholds.yaml:14#98f240ed`. Injected text: case-19 `eval/cases.yaml:181#c69b2162` and its threshold `eval/thresholds.yaml:20#f0caab24` | The hazard list is short, 4 rows `spec/03-regulations.md:75#60c1cfb4`. Open: a full hazard analysis |
| ISO14971-04 | A model or prompt change needs a new eval run (red line CL-9) `spec/03-regulations.md:96#ea74f780`. The results file holds a code hash of `src/`, `models.yaml` and the prompt, and a test fails when the hash is old `scripts/tests/test_results_fresh.py:14#8910a025` | Open: no step reviews the hazard list itself when the model changes |
| IEC62366-04 | One wrong use is known: trust without a check. False alarms can kill trust `spec/02-compiled-spec.md:45#7cfde73f`, and each finding shows its evidence and its source `src/pipeline/contract.py:9#8a991758`. A wrong `unclear` from the question-mark rule shows a flag and does not hide a gap | Open: a list of wrong uses from a usability test |
| EHDS-02 | No. The prototype writes its own audit file only `src/audit/line.py:158#11a315ee`. The target product writes an EHR AuditEvent for each read, joined through the HMAC patient reference ("Logging under PDL" in `docs/architecture.md`) | Open: not built |

## Answers that need a decision by Acme

These rows ask for a policy, a contract or a person. The code cannot answer them. The owner decided each row for the synthetic prototype on 2026-12-15 (decisions S23 to S30 in [spec/02-decisions.md](../spec/02-decisions.md)). Each answer cites its decision and gives the fact that the code shows. The decisions do not apply to real data: "Gate before real data" stays as a rule, and real data needs a new decision.

| Rule | Answer | Open part |
|---|---|---|
| PDL-04 | Accepted for the prototype on these facts (S30 `spec/02-decisions.md:61#499f48dc`). The prototype reads one file as the fixed user `cli-user` `src/cli/main.py:33#f57e64d6`, and it has no service account. The target reads FHIR with the token of the GP and no standing read `docs/architecture.md:124#f8446bbd`. Decided for the prototype only (S23 `spec/02-decisions.md:54#2c643b0c`). Real data needs a new decision. | Gate before real data: the access design of the EHR |
| EHDS-03 | Accepted for the prototype on these facts (S30 `spec/02-decisions.md:61#499f48dc`). The check shows only data from the bundle of the referral. The target reads with the token of the GP, so the EHR applies its own access rules `docs/architecture.md:124#f8446bbd`. Decided for the prototype only (S23 `spec/02-decisions.md:54#2c643b0c`). Real data needs a new decision. | Gate before real data: a test against the EHR access rules |
| OSL-03 | Accepted for the prototype on these facts (S30 `spec/02-decisions.md:61#499f48dc`). No supplier sees record text in this build: the default model runs on the laptop `models.yaml:33#6c5a81b1`, and the OpenRouter routes get synthetic text only. The record never goes to the model. Decided for the prototype only (S23 `spec/02-decisions.md:54#2c643b0c`). Real data needs a new decision. | Gate before real data: a contract or a DPA with a duty of secrecy for the AI Gateway supplier |
| GDPR-09 | A DPIA is not necessary while the data is synthetic (S27 `spec/02-decisions.md:58#b291ae8a`). If real data is allowed, a DPIA and the PDL access log become release gates `docs/architecture.md:193#f6a28376`. Decided for the prototype only (S23 `spec/02-decisions.md:54#2c643b0c`). Real data needs a new decision. | Gate before real data: the DPIA |
| HSLF-04 | The owner reviews the audit log each week (S24 `spec/02-decisions.md:55#7f6223aa`). The runbook gives the reviewer `docs/runbook.md:69#fa691dbc`, the interval and the scope of the review. The check writes one content-free line per check `src/audit/line.py:158#11a315ee`. Decided for the prototype only (S23 `spec/02-decisions.md:54#2c643b0c`). Real data needs a new decision. | None for the prototype |
| HSLF-05 | The audit files stay for 10 years, as in PDL practice (S25 `spec/02-decisions.md:56#a4978b20`). The default sink writes one file for each UTC day (ADR 0021) `src/audit/line.py:180#86f58c1c`, and the runbook gives the retention `docs/runbook.md:72#2eca2009`. No job moves or deletes a file yet. Decided for the prototype only (S23 `spec/02-decisions.md:54#2c643b0c`). Real data needs a new decision. | Open: a store and a task that apply the retention to whole files |
| NIS2-04 | An alert follows the incident path in the runbook (S29 `spec/02-decisions.md:60#0ce69d05`). The Monitor section names each alarm from the audit fields `docs/architecture.md:164#752b0420`, and the runbook gives the incident path and the outage steps `docs/runbook.md:39#45f7bedf`. Decided for the prototype only (S23 `spec/02-decisions.md:54#2c643b0c`). Real data needs a new decision. | Open: no Alertmanager sends the rules of `ops/alerts.yaml` yet |
| ISO14971-03 | The owner accepts the residual risk for synthetic data only (S26 `spec/02-decisions.md:57#1c045e90`). The hazard table has a control and a test for each hazard `spec/03-regulations.md:75#60c1cfb4`. Decided for the prototype only (S23 `spec/02-decisions.md:54#2c643b0c`). Real data needs a new decision. | Gate before real data: a new risk acceptance |
| IEC62366-03 | A usability test with GPs occurs before each GP pilot (S28 `spec/02-decisions.md:59#3ae4410c`). No user has tried an output screen, because no screen is built. The web page R-S1 is cut `spec/02-compiled-spec.md:118#af10ad97`. Decided for the prototype only (S23 `spec/02-decisions.md:54#2c643b0c`). Real data needs a new decision. | Gate before a GP pilot: a usability test with GPs |
