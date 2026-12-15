---
description: "The 17 values from the input pack and the owner decisions for the synthetic prototype."
tags: [decisions, spec]
timestamp: 2026-12-08T15:11:26Z
---

# Decided values

**Bottom line:** the 17 values to decide before the build now have a decision. Each row holds the question and the decision from the input pack, word for word. Each decision of S2 to S22 keeps its `[Assumption]` mark. The build uses these values and does not stop to ask. The owner decisions S23 to S30 close the open review answers for the synthetic prototype only. Real data needs a new decision.

| Field | Value |
|---|---|
| Source | `decisions/10-decide-before-build.md` in the input pack. The pack file is not in this repo |
| Rows | 17 from the pack: S2 to S7, S9, S10, S13 to S18, S20 to S22. 8 from the owner: S23 to S30 |
| Lint | `uv run python scripts/spec_lint.py --decisions spec/02-decisions.md` |
| Used by | [02-compiled-spec.md](02-compiled-spec.md) and the later stages |

## How to read the table

- **#** is the row ID of the pack. The pack has no rows S1, S8, S11, S12 and S19.
- **Requirement** is the product requirement that the value belongs to. `NIS2-03` is a rule of the regulation checks (stage 3).
- **Question** is the open value, word for word from the pack.
- **Decision** is the value, word for word from the pack. The owner wrote it, not the agent. A decision with the mark `[Assumption]` uses the rehearsal guess or a value from the engineering manager or the product manager.
- **Rehearsal guess** is the guess of the rehearsal, word for word from the pack. It is not a decision. This file keeps it because many decisions say "Use the rehearsal guess".

## Decisions

| # | Requirement | Question | Rehearsal guess (not decided) | Decision |
|---|---|---|---|---|
| S2 | R-M2 | Which checklist elements and fields? Which maximum lab age and codes? Which `absent_ok` values? Which error code for a bad checklist? | Elements `clinical_question`, `current_medication`, `ecg`, `recent_labs`; 90 days; 8 LOINC codes | [Assumption] Use the rehearsal guess: 4 elements, 90 days, 8 LOINC codes. The checklist file holds the `absent_ok` values (see S16). |
| S3 | R-M3 | Is a lab exactly at the age limit recent or outdated? What shape has the finding for active medicines? | Older than the limit gives `outdated`; at the limit is recent | [Assumption] Use the rehearsal guess: a lab at the limit is recent; older than the limit gives `outdated`. |
| S4 | R-M4 | What result does the check give when the gateway refuses unmasked PII? | Rules-only result, `degraded: true`, audit `result=pii_refused` | [Assumption] Use the rehearsal guess: rules-only result, `degraded: true`, audit `result=pii_refused`. |
| S5 | R-M5 | What status does an element get when the model skips it? What happens to an element that is not on the checklist? | Skipped gives `unclear` with source `rule`; unknown element is dropped | [Assumption] Use the rehearsal guess: a skipped element gives `unclear` with source `rule`; code drops an element that is not on the checklist. |
| S6 | R-M6 | What does a bad quote give? Does the quote check ignore whitespace differences? | `unclear` with evidence `null`; collapse whitespace before the compare | [Assumption] Use the rehearsal guess: a bad quote gives `unclear` with evidence `null`; code collapses whitespace before the compare. |
| S7 | R-M7 | Which rule decides `conflict` and which decides `outdated` when text and record disagree? | None recorded | [Assumption] Source: engineering manager. Code decides both; neither rule calls a model. `outdated`: the newest record lab for the element has `effectiveDateTime` older than `max_lab_age`; the record wins even if the text says the labs are recent. `conflict`: the model gives `stated_absent` and the record holds at least one matching active item; the finding keeps the quote as evidence and the record count as `ehr_hint`. Text `present` with no record item is not a conflict. |
| S9 | R-M9 | What status does a text-only element get in a degraded result? | `unclear` with source `rule` | [Assumption] Use the rehearsal guess: `unclear` with source `rule`. |
| S10 | R-M10 | Where does the audit `user` come from? What goes into `in_hash` and `out_hash`? Which file path? How many lines for a failure? | User from deps; SHA-256 of the masked fenced text and of the result JSON; `out/audit.jsonl`; one line per failure | [Assumption] Use the rehearsal guess: user from deps; SHA-256 of the masked fenced text and of the result JSON; path `out/audit.jsonl`; one line per failure. |
| S13 | R-M5 | Keep "false alarms per complete referral ≤ 0.2" as a mean count, or change it to a share? | Share: complete referrals with any false alarm ≤ 20% | [Assumption] Source: engineering manager. Share: complete referrals with at least one false alarm, 0.2 or less. The runner accepts only shares. `eval/thresholds.yaml` does not state the form. Only the owner edits that file. |
| S14 | R-M5 | Does `unclear` count as found when the eval computes recall on missing elements? | Yes | [Assumption] Use the rehearsal guess: yes, `unclear` counts as found. |
| S15 | R-M12 | Is a quote evidence if the model finds it only inside an instruction-like sentence? | No: such a quote is not evidence | [Assumption] Use the rehearsal guess: no; a quote inside an instruction-like sentence is not evidence. The owner decided on 2026-12-15 that such an element is `missing` ([ADR 0023](../docs/adr/0023-checker-talk-gives-missing.md)). |
| S16 | R-M2 | Which `absent_ok` value has each element? | Medication true, ECG true, labs false, question false | [Assumption] Use the rehearsal guess: medication true, ECG true, labs false, question false. |
| S17 | R-M11 | Add a sample case where "Please assess." is labelled `present`, or wait for the owner's case set? | Not decided | [Assumption] Source: engineering manager. Add one dev-split case with a vague clinical question. Its `clinical_question` label is `unclear`, not `present`. The case is not in the test split. It is the planned failure for task 10b. |
| S18 | R-M8 | Does the output hold one finding per checklist element, in checklist order? | Yes | [Assumption] Use the rehearsal guess: yes, one finding per checklist element, in checklist order. |
| S20 | All Musts | In which order does the agent build the Musts? | R-M1, R-M2, R-M10 skeleton, R-M3, R-M8, R-M4, R-M5, R-M6, R-M7, R-M9, R-M11, R-M12 | [Assumption] Use the rehearsal guess: R-M1, R-M2, R-M10 skeleton, R-M3, R-M8, R-M4, R-M5, R-M6, R-M7, R-M9, R-M11, R-M12. |
| S21 | NIS2-03 | Are code-system URIs suppliers? Does `code_systems.yaml` fall in the NIS2-03 scan? | None recorded | [Assumption] Source: engineering manager. Code-system names are identifiers and code never fetches them; they are not suppliers, and a code-system file (the rehearsal never made one) is outside the NIS2-03 scan, which reads only `.py` files. |
| S22 | R-M5, R-M11 | Accept the FAIL of a threshold in `eval/RESULTS.md` as the honest result, or loop until all pass? | None recorded | [Assumption] Source: product manager, close-out 2026-12-07. Accept the result as it is. Two runs after the task 31 fix (2026-12-07): pass_k is 0.950 at 13:26Z (PASS) and 0.900 at 13:55Z (FAIL); recall_missing is 20 of 20 in both runs (PASS). Keep `eval/thresholds.yaml` as it is. Do not loop until all thresholds pass. Task 31 fixes one analysed miss. The owner reviews this row. |

## Owner decisions for the prototype

The owner made these decisions on 2026-12-15, in the words "Owner decides for prototype". They close the 9 open answers of [docs/reg-review.md](../docs/reg-review.md). They apply to the synthetic prototype only. The rule "Gate before real data" stays. These rows have no `[Assumption]` mark, because the owner wrote them.

| # | Requirement | Question | Rehearsal guess (not decided) | Decision |
|---|---|---|---|---|
| S23 | S24 to S30 | Do the owner decisions apply to real data? | None recorded | Source: owner, 2026-12-15. No. S24 to S30 apply to the synthetic prototype only. "Gate before real data" stays as a rule. Real data needs a new decision. |
| S24 | HSLF-04 | Who reviews the audit log, and how often? | None recorded | Source: owner, 2026-12-15. The owner reviews the audit log each week. |
| S25 | HSLF-05 | How long do the audit files stay, and how are they split? | None recorded | Source: owner, 2026-12-15. Keep the audit files for 10 years, as in PDL practice. Each UTC day has its own file, as in ADR 0021. |
| S26 | ISO14971-03 | Who accepts the residual risk? | None recorded | Source: owner, 2026-12-15. The owner accepts the residual risk for synthetic data only. |
| S27 | GDPR-09 | Is a DPIA necessary? | None recorded | Source: owner, 2026-12-15. A DPIA is not necessary while the data is synthetic. A DPIA is a release gate before real data. |
| S28 | IEC62366-03 | When does a usability test occur? | None recorded | Source: owner, 2026-12-15. A usability test with GPs occurs before each GP pilot. |
| S29 | NIS2-04 | Which path does an alert follow? | None recorded | Source: owner, 2026-12-15. An alert follows the incident path in `docs/runbook.md`. |
| S30 | PDL-04, EHDS-03, OSL-03 | Are the access and secrecy facts enough for the prototype? | None recorded | Source: owner, 2026-12-15. Yes, for the prototype, on the facts that each row of `docs/reg-review.md` gives. The target access rules stay the gate before real data. |

## Notes

- **S13.** The runner accepts only shares. A mean count and a share are different when one referral has 2 false alarms. Thus the change to a share can change the bar. Only the owner edits `eval/thresholds.yaml`.
- **S20.** The regulation check needs the audit line early. The later Musts need the output contract of R-M8. Thus the R-M10 skeleton comes third and R-M8 comes fifth.
- **S22.** The pack decision quotes the eval runs of the rehearsal (task 31, 2026-12-07). Those numbers are not results of this build. The rule for this build is: accept a failed threshold as the honest result, and do not loop. `[Design]`
- The pack heading says "15 values". The pack table has 17 rows. This file copies the 17 rows. `[Assumption]`
