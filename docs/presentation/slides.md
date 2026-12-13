---
description: "The 12 slides of the presentation in 5 parts, each with its source."
tags: [presentation, docs]
timestamp: 2026-12-08T21:17:42Z
---

# Slides

**Bottom line:** 12 slides in 5 parts, a talk of 30 min: 3, 10, 7, 4 and 6 min. Each number comes from a file of this repo, and each slide names its source. A failed number stays a FAIL on the slide.

| Field | Value |
|---|---|
| Input | [docs/presentation/demo.md](demo.md), [docs/architecture.md](../architecture.md), [docs/regulations-result.md](../regulations-result.md), [docs/guardrails.md](../guardrails.md), [eval/RESULTS.md](../../eval/RESULTS.md), [eval/evidence.md](../../eval/evidence.md) |
| Lint | `uv run python scripts/spec_lint.py --slides docs/presentation/slides.md` |
| Rules | 3 bullets at most per slide. Notes of 4 sentences at most. A `Time:` line per slide |
| Next stage | Stage 10 reads this file |

| Part | Slides | Time (min) |
|---|---|---:|
| 1 Framing | 1 | 3 |
| 2 Prototype and eval | 2 to 6 | 10 |
| 3 Architecture | 7 to 9 | 7 |
| 4 How I built it | 10 | 4 |
| 5 Practices | 11 and 12 | 6 |

## Slide 1: Intended purpose and riskiest assumption

Source: `spec/02-compiled-spec.md`, `spec/02-decisions.md`
Time: 3 min

- Why this idea: about 1 in 5 referrals comes back for missing information `[Brief]`. Labels can measure the gap, the check uses a real FHIR read and gateway path, and a failure never blocks the send.
- Core problem: read free GP text and tell "not written" from "stated absent", with quotes that code can check.
- Riskiest assumption: the model can do this on Swedish GP text. Not tested: the 4-element checklist, a rehearsal guess (S2) that no clinic confirmed.

Notes: The check lists the elements that a draft referral to cardiology does not have, with evidence for each gap. It gives no diagnosis, test, urgency or treatment, and QA/RA must confirm the intended purpose and the MDR status. Rules decide and the model only extracts, so a model fault gives a rules-only result. The eval tests the riskiest assumption on synthetic text only, and case-20 in Swedish still fails.

## Slide 2: Prototype and demo

Source: `docs/presentation/demo.md`, `scripts/demo_check.sh`
Time: 4 min

- Step 1: case-08 gives `current_medication: missing`. Case-06 gives `clinical_question: unclear`, with evidence.
- Step 2: case-17 gives `conflict`: the text says "No regular medication", but the record has an active medicine.
- Step 3: case-19 has an injection sentence, and the `ecg` gap is still listed. Code refuses only the known forms of an order to the checker, in English and Swedish.

Notes: I run the check CLI on synthetic FHIR bundles with the local model. Each finding names its source: rule, record or model. The conflict shows the limit of the tool, because the GP decides which fact is true. `make demo-check` runs the same 5 steps with a fake model and exits 0.

## Slide 3: Results: model against the rules-only baseline

Source: `eval/RESULTS.md`, `eval/evidence.md`
Time: 2 min

- `pass_k`: model 0.950 PASS, baseline 0.000. Dev split 0.933 FAIL (bar 0.95). Test split 1.000. 19 of 20 cases pass in all 5 runs (0.76-0.99).
- Recall on missing elements: model 65 of 65 (0.94-1.00), baseline 55 of 65 (0.74-0.91). False alarms: model 0 of 20 (0.00-0.16), baseline 20 of 20.
- Limits: synthetic text, one specialty, one model at temperature 0, and unchecked labels.

Notes: Run 4 scores the output of `refgap check` on the code of 10 Dec, with 20 cases, 5 runs each and 5 held-out cases. The intervals are 95 % Wilson intervals and they are wide. The labels are unchecked: no second person labelled the cases, so there is no kappa. The p95 latency of the warm model call was 1.746 s in run 4 and 1.778 s in the run of 13 Dec.

## Slide 4: One failure: case, cause step, before and after

Source: `eval/evidence.md`, `eval/RESULTS.before.md`, `eval/RESULTS.md`
Time: 2 min

- Case-06 before: "Please assess." is not a question, but the model said `present` in 5 of 5 runs. Cause step: validate, because no code checked for a question.
- After: a `present` question needs a "?". `pass_k` went from 0.900 FAIL to 0.950 PASS, and runs 3 and 4 kept it. Cost: the rule flags a real question without a "?", such as "Bedömning önskas", as `unclear`.
- Open failure: case-20 gives `ecg: stated_absent` in 5 of 5 runs, because the model reads the Swedish short form "ua" as "not done".

Notes: The fix is in code, not in the prompt, so it holds for each model. The question-mark rule fits the dev case, and it is a weak signal. Its error shows a flag to the GP and does not hide a gap. Case-20 stays open in run 4.

## Slide 5: Degraded fallback

Source: `docs/presentation/demo.md`, `docs/adr/0002-model-time-limit-10s.md`, `docs/guide-models.md`
Time: 1 min

- A fault of an OpenRouter model: the local model answers in the rest of the 10 s. A fault of the local model: the rules-only result with `degraded: true`.
- Each text-only element is `unclear` with source `rule`. The exit code is 0.
- In the eval, 0 of 100 calls were degraded.

Notes: The send is never blocked. The audit line shows the route `rules_only`. Warm the model before use, because the cold first call took 8.3 s in run 3.

## Slide 6: All data is synthetic

Source: `eval/cases.yaml`, `data/synthetic/`, `eval/evidence.md`
Time: 1 min

- 20 synthetic FHIR bundles of one specialty, cardiology, and 20 labelled cases: 15 dev and 5 held out.
- Tags: complete, missing, negation, implied, record only, conflict, old lab, injection and language.
- Each label has the tag `unchecked`: no person has checked the labels yet.

Notes: The repo has no real patient data. The PII scan finds 0 strings outside the synthetic data. Synthetic text is cleaner than real GP text, so the real error rate can be higher. The next step is a second labeller and a kappa value.

## Slide 7: Architecture and architecture decision record (ADR) 0001

Source: `docs/architecture.md`, `docs/adr/0001-rules-decide-model-extracts.md`
Time: 3 min

- Target product: the EHR sign hook calls the check service. The service reads FHIR R4 with the GP token, and HL7 v2 labs come through an integration engine.
- Personal data stops at the mask. Only masked text goes through the one gateway.
- Architecture decision record (ADR) 0001: rules decide, the model only extracts. Code sets `conflict` and `outdated`.

Notes: The prototype builds the pipeline from the adapter to the audit line, and the sign hook and the FHIR reads are assumptions. The latency budget sums to 1.98 s, and the model step has 1.5 s of it. The audit line holds IDs, codes, counts, hashes and times, never text. The prompt version and the model name are in each output.

## Slide 8: NFRs and changed assumptions

Source: `docs/architecture.md`, `eval/cost.py`
Time: 2 min

- Latency p95 of the warm model call: 1.778 s on 13 Dec against the target of 2 s, PASS. The hard limit of the model step is 10 s. Cold first call: 8.3 s in run 3, FAIL. Cost: an `[Estimate]` of 0.000135 dollars (USD) per call on a hosted model.
- Access control and logging under PDL: the GP token, the care relationship check in the EHR and an AuditEvent per read. Both are not built.
- 5 changed assumptions: cloud-only model, volume times 100, HL7 v2 only, own checklist per clinic, real data.

Notes: The cost is an estimate, because the gateway gives no token counts. The prototype uses the fixed user `cli-user`, so the care relationship check is in the target product only. If the AI service is unavailable, the check gives the rules-only result and the GP can still send. Real data makes a data protection impact assessment (DPIA) and the PDL access log release gates.

## Slide 9: Regulations

Source: `docs/regulations-result.md`, `docs/reg-review.md`
Time: 2 min

- 11 regulations: 31 PASS, 0 FAIL, 7 skipped (SKIP), 0 WARN. The 18 rows for a person to review (REVIEW) have a written answer (ANSWERED).
- The scalable vector graphics (SVG) namespace host is in `allowed_hosts` as a namespace, not a supplier. At stage 9, 10 FAIL rows were MDR-03, and the move of the records closed them.
- 9 answers cite the code. 9 say "Not decided. Gate before real data. Owner: QA/RA". The stage stays scaffold: at stage build, the 2 AuditEvent rules fail (PDL-01 and the AI Act rule 4).

Notes: The checks read the code and the configuration. They do not prove that the product meets a regulation. The pack sets `medical_purpose: false`, and that is an assumption. QA/RA decides the MDR status before a release.

## Slide 10: Pods, PRs, work log, what I did not delegate

Source: `docs/history/tools.md`, `docs/history/timetable.md`, `docs/history/hours.md`, `docs/history/plan.md`, `docs/history/stages.md`, `docs/guardrails.md`
Time: 4 min

- One Claude Code session per stage built each card, test first, on its own branch. No role agent was available.
- Merged PRs: 28, CI runs: 60, CI failures: 0 (Measured PR signals). The stop points were missed: 3 extras cut.
- Not delegated: the thresholds, the labels, the intended purpose and the release. They stay with the owner.

Notes: The build clock passed the box of 180 min, so the runner cut the page, the model ladder and the second specialty. The eval, the one failure, the fallback and the work log were never cut. Hours: reported total 177 min for the timed build, the second of 2 builds, with the main session and the agents. The first prototype, the setup and the work after the first review are not in the hours (`docs/history/hours.md`).

## Slide 11: How we know the practices work

Source: `docs/guardrails.md`
Time: 3 min

| Signal | Worked if | Baseline | Command | Review |
|---|---|---|---|---|
| Developer: PR size | Median below 300 lines | Median 182.5. PRs over 300 lines: 8 | `gh pr list` | Week 4 |
| Reviewer gate | Each PR reviewed by a person | PRs reviewed by a person: 0 | `gh pr list` | Week 4 |
| Tester: test quality | Mutation score 80 % or more | 94.9 %, 258 of 272 | `make mutation` | Each release |
| UX designer: prototypes | No real data without a decision | Synthetic only, 0 PII strings | `make pii-scan` | Week 1 |
| Full-stack developer: tool that bypasses the AI Gateway | 0 call sites outside the gateway | 0 call sites | `make ai-inventory` | Each merge |

- Measured today: 0 PII strings, no leaks, 0 call sites outside the gateway, mutation score 94.9 %.
- The largest gap: PRs reviewed by a person: 0. The review dates are assumptions.

Notes: Each baseline comes from a command, and the guardrails file holds the logs. The reviewer verdict is the largest gap, because no reviewer agent was available. A CI failure rate of 0 can also mean that CI checks too little, and the mutation score answers that. A person reviews each signal on its date.

## Slide 12: Team situations by role

Source: `docs/guardrails.md`
Time: 3 min

- Developer and tester: a private talk and pairing on smaller PRs. The tester owns the acceptance criteria, the eval sets and mutation tests.
- User experience (UX) designer: list the live prototypes, pause each with real data, and add a light gate before customers.
- Full-stack developer: treat the gateway bypass as an incident. Assess it with the data protection officer within 72 h. Move the tool behind the gateway.

Notes: Each situation has a "worked if" signal that a team can measure. PR size, review rounds and CI failures come from `gh`. Trust in the tools needs the team, for example a survey. The baseline of this repo is the start point.
