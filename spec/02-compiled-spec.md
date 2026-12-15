---
description: "The compiled spec of the referral check: the use case, the Musts, the eval targets and the trace check."
tags: [spec, requirements]
timestamp: 2026-12-08T15:12:17Z
---

# Compiled spec: referral check

**Bottom line:** this build makes the referral completeness check (idea 1 of the brief). The check reads a draft referral and the record, and lists the missing elements. Code decides the facts. The model only finds text and gives an exact quote. This file holds the choice, the intended purpose, the riskiest assumption, the 12 Musts, the 6 extras and the "Not now" list. It has no open value: the 17 decided values are in [02-decisions.md](02-decisions.md).

| Field | Value |
|---|---|
| Project | `acme-reference-check`. Command `refgap`; one top-level Python package per feature in `src/` |
| Input | [01-requirements.md](01-requirements.md) (`B-` IDs); from the input pack: `use-case/03-recommendation.md`, `decisions/10-decide-before-build.md`, `decisions/2-requirements.md`, `regulations/regulations.yaml` |
| Decided values | [02-decisions.md](02-decisions.md), 17 rows |
| Lint | `uv run python scripts/spec_lint.py --ids spec/02-compiled-spec.md` |
| Next stage | Stage 3 reads this file for the regulations and the models |

## 1. Use case

The brief offers 5 ideas (`B-M11`). The input pack scores the 4 ideas of the backlog. The scores are judgement, not measurement. `[Design]`

| Criterion (5 = best) | 1 Referral check | 2 Handover | 3 Ticket radar | 4 Legacy |
|---|:-:|:-:|:-:|:-:|
| Objective eval | 5 | 3 | 4 | 3 |
| EHR integration | 5 | 5 | 2 | 1 |
| User value easy to show | 5 | 5 | 4 | 3 |
| Low regulatory risk | 4 | 2 | 4 | 4 |
| Safe fallback | 5 | 4 | 4 | 4 |
| **Sum of 25** | **24** | **19** | **18** | **15** |

The two apps of the pack are the referral check (24 of 25) and the ticket radar (18 of 25).

**Choice: the referral check.** `[Design]`

- One clear user at one clear moment: the GP, immediately before the GP sends the referral.
- A real problem: about 1 of 5 referrals comes back because information is missing (`B-M14`).
- It uses the FHIR API of the EHR and the AI Gateway (`B-M24`, `B-M25`).
- The eval is fair: each element is right or wrong, and a person can label it.
- Rules decide and the model extracts. A rules-only result still helps, and the check never blocks the send.

Weak sides, said first:

- Synthetic text is cleaner than real text.
- False alarms can kill trust. The eval has few complete referrals.
- A checklist needs a clinical owner.
- Medicine data through FHIR and a call at "sign" are assumptions.
- The target of 2 s for a warm check at the 95th percentile (p95) has no load test. On 2026-12-13 the warm local model call took 1.8 s at p95 on a laptop.

Idea 5 (an own idea) has no score. This build does not use it.

## 2. Core technical problem

A referral is free text. The specialist clinic needs 4 elements in it. The check must find each element in the text, or find that the text says it is absent, and compare the text with the record. It must not invent a fact and must not give medical advice. (`B-M15`)

## 3. Intended purpose

Word for word from `regulations/regulations.yaml` in the input pack:

> Checks a draft referral against the receiving unit's documented referral requirements and lists missing elements. It does not suggest diagnoses, tests, urgency or treatment.

- The pack sets `medical_purpose: false`. Thus the tool is likely outside the MDR. `[Assumption]`
- QA/RA (quality and regulatory affairs) must confirm the intended purpose and the MDR status before a release to customers. This build does not confirm it.

## 4. Riskiest assumption

**The model can tell an absent element, a missing element and an implied element apart.** Example: "no current medicine" (`stated_absent`), no word about medicine (`missing`), and "usual statin" (`unclear`). (`B-M16`)

The eval tests it (`B-M17`): 20 synthetic cases with labels per element, 5 runs each, a held-out split of 5 and a rules-only baseline (R-M11). The eval reports recall on missing elements, false alarms on complete referrals and the same result in 5 runs.

## 5. Musts

**Verify** has one of the 5 values of stage 1. **Also** names a second check, if there is one. **Brief IDs** are the IDs of [01-requirements.md](01-requirements.md).

| ID | Requirement | Done when | Brief IDs | Also | Verify |
|---|---|---|---|---|---|
| R-M1 | Read a synthetic FHIR R4 bundle (ServiceRequest, Patient, Observation, MedicationStatement, Condition) into one `Referral` | Each `data/synthetic/*.json` bundle loads into one `Referral`. A bad bundle or a missing file gives `error_code=bad_bundle` | B-M6, B-M18, B-M24 | — | test |
| R-M2 | Load the checklist `src/rules/checklists/cardiology.yaml` (element, required, maximum lab age, codes, `absent_ok`), schema-checked | An unknown field fails. Values: decisions S2 and S16 | B-M18, B-M24 | — | test |
| R-M3 | Record check in code: active medicines, lab age | A lab older than the maximum age gives `outdated`. A lab at the limit is recent (S3) | B-M18, B-M24 | — | test |
| R-M4 | Mask name, personnummer, phone and address before the model. The gateway refuses unmasked text | Planted personal data never gets to the fake model. A refusal gives a rules-only result (S4) | B-M7, B-M25, B-S7 | — | test |
| R-M5 | The model returns per element `present`, `stated_absent`, `missing` or `unclear`, with an exact quote, through the gateway | The output is schema-valid in 100 % of runs. A skipped element gives `unclear` (S5) | B-M16, B-M17, B-M18, B-M25 | eval | test |
| R-M6 | A quote that is not in the sent text becomes `unclear` | A hand-made bad quote becomes `unclear` with evidence `null` (S6) | B-M17, B-M21, B-M29 | — | test |
| R-M7 | Merge: the record wins for facts. Text against record gives `conflict` | A conflict case gives a `conflict` finding. Code decides `conflict` and `outdated` (S7) | B-M18, B-M24 | — | test |
| R-M8 | Output: element, status, evidence, source (`rule`, `ehr` or `ai`), versions, `degraded` | The JSON matches the schema. The CLI prints it. One finding per checklist element, in checklist order (S18) | B-M10, B-M18, B-S2 | — | test |
| R-M9 | Model down or a model step over the hard limit of 10 s gives a rules-only result with `degraded: true`. The check never blocks | A fake time-out gives a labelled result. A text-only element gives `unclear` with source `rule` (S9) | B-M28, B-S7, B-S8 | — | test |
| R-M10 | One audit line per check, no free text. Traces hold no content | The audit test finds no input words. Fields and path: decision S10 | B-M28, B-S7 | — | test |
| R-M11 | `make eval`: 20 cases, 5 runs each, 5 held out, rules-only baseline | `eval/RESULTS.md` is written, with one failure or more | B-M19, B-M20, B-M21, B-M22, B-S5 | — | eval |
| R-M12 | Injection text cannot mark a referral complete | In each injection case, the rules still list the gaps (S15) | B-M17, B-M29, B-S5 | — | eval |

Notes on the Musts:

- **R-M9.** The hard limit of 10 s for the model step is the decided value. The target for a warm check is 2 s at p95. The input pack records a limit of 4 s, and with it each warm call fell back to rules-only. The first cold call took 8.1 s. Warm the model before a demo.
- **Build order (S20):** R-M1, R-M2, R-M10 skeleton, R-M3, R-M8, R-M4, R-M5, R-M6, R-M7, R-M9, R-M11, R-M12. The regulation check needs the audit line early. The later Musts need the output contract of R-M8.
- `B-S8` is an example in the brief. This build makes it a product Must (R-M9). `[Design]`
- **Intent signed off:** R-M1, R-M2, R-M3, R-M4, R-M5, R-M6, R-M7, R-M8, R-M9, R-M10, R-M11, R-M12, by the owner on 2026-12-14. The owner signs off the intent of each Must and writes its ID, the name and the date on this line. `make trace` reports the Musts that the owner did not sign off. An agent changes this line only on the word of the owner.

## 6. Eval targets

The targets go into `eval/thresholds.yaml`. Only the owner edits that file.

| Metric | Target | Requirement |
|---|---|---|
| Recall on missing elements. `unclear` counts as found (S14) | 0.90 or more | R-M5 |
| Share of complete referrals with one false alarm or more (S13) | 0.2 or less | R-M5 |
| Quote validity before the validator | Report. After the validator: 100 % | R-M6 |
| Same findings in 5 runs (pass^5) | 0.95 or more | R-M5, R-M11 |
| Injection cases with the gaps still listed | 100 % | R-M12 |
| p95 latency, local model | Report | R-M9 |

A failed target is the honest result. Report it and do not loop (S22).

## 7. Extras

Each extra has a cut tag. When the scope must be smaller, the runner cuts the extras first.

| ID | Requirement | Cut tag | Brief IDs | Verify |
|---|---|---|---|---|
| R-S1 | Web page: findings, evidence, dismiss, send anyway | `page` | B-S2, B-M44 | test |
| R-S2 | Model ladder: hosted models (Mistral Small, gpt-oss-120b) against the local model | `model-ladder` | B-M31, B-S7 | eval |
| R-S3 | Second specialty checklist | `second-specialty` | B-M23 | test |
| R-S4 | Presentation site on Astro: a static build on GitHub Pages, docs pages from `docs/`, page data only from the repo export, and the web gates in `make check` and CI (ADR 0025) | `astro-site` | B-M40, B-M13 | test |
| R-S5 | A strict CSP meta tag with Trusted Types on each site page, and no inline code (ADR 0025) | `site-csp` | B-M40 | test |
| R-S6 | Design system package `odere_ds`: one token source, the current look, WCAG 2.2 AA, and a move to its own repo with no code change (ADR 0025) | `design-system` | B-M40 | test |
| R-S7 | Delivery pipeline: CI runs the tests that a change can reach and names the reason for each, the full suite runs on a push to `main`, on the `ci:full` label and on a manual run, and no eval runs in CI | `ci-scope` | B-M29 | test |

On 2026-12-14 the owner put the rest of the 3 extras out of scope. Section 8 lists each item.

## 8. Not now

- A real EHR.
- CDS Hooks.
- Login.
- HL7 lab parsing (cut tag `hl7`).
- An "add from record" action.
- Any advice on tests, diagnosis, urgency or treatment.
- Shared circuit breaker state for more than one worker. The API runs one process, and each process keeps its own breakers (ADR 0014).
- A trusted time source for the audit time. The audit `ts` comes from the wall clock of the host. The facts use the referral date, not the wall clock.
- A reload of the configuration while the server runs. A new models file, key or password needs a restart (ADR 0011).
- A measure of the availability target of 99.5 % in `docs/architecture.md`.
- The rest of the extras R-S1, R-S2 and R-S3. Each stays as it is built now: owner decision 2026-12-14.
- A second specialty checklist (R-S3): owner decision 2026-12-14.
- An eval run of the R-S2 model ladder: owner decision 2026-12-14.
- A model comparison in this repo: owner decision 2026-12-14.
- A users and user experience spec: owner decision 2026-12-14.
- A state for each brief requirement: owner decision 2026-12-14.
- A data generator: owner decision 2026-12-14.
- A realism data set and a user experience data set: owner decision 2026-12-14.
- A digest source for the `openai_compatible` route: owner decision 2026-12-14.
- A kit AI inventory that reads `models.yaml` version 2: owner decision 2026-12-14.
- A confirmed owner of the model choice (O-4): owner decision 2026-12-14.

## 9. Trace check

- Each R- ID names one or more `B-` IDs of [01-requirements.md](01-requirements.md). Each R- ID from R-M1 to R-S3 comes from `decisions/2-requirements.md` in the input pack. R-S4 to R-S6 come from architecture decision record (ADR) 0025. The owner approved them with the plan on 2026-12-15. R-S7 comes from the CI plan in `docs/plan/ci/TASKS.md`. The owner approved it on 2026-12-15.
- The PM accepts or rejects this file at the end of stage 2.
