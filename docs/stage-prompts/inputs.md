---
description: "Each input of the build: where it is, which stage reads it and which repo file holds the result. It also says which inputs stay out of git."
tags: [stage-prompt]
timestamp: 2026-12-08T14:59:59Z
---

# Inputs of the build

**Bottom line:** the build reads the sealed input pack, the brief DOCX inside it and the kit. The pack and the DOCX stay out of git. Stage 6 copies the data, the labels, the thresholds, the test hash and the checklist into git without a byte change.

`PACK` is the folder of the input pack `referral-gap-check`. It is outside every repo, and no stage changes it. `PACK/MANIFEST.sha256` holds the SHA-256 of each pack file. Run `shasum -a 256 -c MANIFEST.sha256` in the pack before stage 1.

## Inputs

| Input | Where | Stage that reads it | Result in this repo |
|---|---|---|---|
| Brief DOCX | `PACK/brief/Case Tech Lead.docx` | 1 | `spec/01-requirements.md`, `spec/01-source-check.md` |
| Stage specs, outline, prompts, roles and GitHub rules | `PACK/stages/` | Each stage | `docs/history/stages.md`, the stage files of this folder |
| The 17 decided values S2 to S22 | `PACK/decisions/10-decide-before-build.md` | 2 | `spec/02-decisions.md` |
| Requirements and thresholds for a cross-check | `PACK/decisions/2-requirements.md` | 2, as a cross-check | `spec/02-compiled-spec.md` |
| Use-case scores and the choice | `PACK/use-case/03-recommendation.md` | 2 | `spec/02-compiled-spec.md`, section 1 |
| Intended purpose and declared regulations | `PACK/regulations/regulations.yaml` | 2, 3 | `spec/02-compiled-spec.md`, section 3; `spec/regulations.yaml` |
| Regulation map | `PACK/regulations/08-regulation-map.md` | 3 | `spec/03-regulations.md` |
| Regulation profile | `PACK/regulations/regulation-profile.yaml` | 3 | `spec/regulation-profile.yaml` |
| Red lines | `PACK/regulations/red-lines.yaml` | 3 | `spec/03-regulations.md`, section 5 |
| Models, routes, heritage and prices | `PACK/models/models.yaml` | 3 | `models.yaml` |
| Model comparison of 21 rows | `PACK/models/model-comparison.md`, `PACK/models/COMPARE.md` | 3 | `spec/04-models.md` |
| Eval thresholds | `PACK/eval/thresholds.yaml` | 3, 5, 6 | `eval/thresholds.yaml`, `docs/test-plan.md` |
| Labelled cases and the hash of the frozen test split | `PACK/eval/cases.yaml`, `PACK/eval/test.sha256` | 6, 8 | `eval/cases.yaml`, `eval/test.sha256` |
| 20 synthetic FHIR bundles | `PACK/data/synthetic/` | 6 | `data/synthetic/` |
| Cardiology checklist | `PACK/checklist/cardiology.yaml` | 6 | `src/rules/checklists/cardiology.yaml` |
| The kit `agentic-dev-kit`, tag `v0.3.0` | Git, pinned in `pyproject.toml` | 0, then 4 to 10 | `Makefile`, `devkit.toml`, `.claude/settings.json` |

## Specs that a stage extracts from the DOCX

Only stage 1 reads the DOCX. Each later stage reads these extracted specs and not the DOCX. If a stage needs a brief fact that is not here, it reads the DOCX with `scripts/brief_text.py` and adds the requirement first.

| Spec | Stage | Repo file | Later stages that read it |
|---|---|---|---|
| Brief Musts `B-M<n>` and suggestions `B-S<n>`, each with a quote, a source and a check | 1 | `spec/01-requirements.md`, "Requirements" | 2, 5, 9 |
| The time box (`B-M1`), the 5 presentation parts, the 4 team situations (`B-M35` to `B-M38`), the hours (`B-M43`) | 1 | `spec/01-requirements.md`, "Requirements" | 9, 10 |
| The deliverables, one ID each | 1 | `spec/01-requirements.md`, "Deliverables" | 10 |
| The candidate ideas with their facts | 1 | `spec/01-requirements.md`, "Ideas" | 2 |
| The regulated industry, the electronic health record (EHR), the AI Gateway, the team and the toolchain | 1 | `spec/01-requirements.md`, "Context facts" | 2, 3, 9 |
| The hash, the hidden-content counts and the lines that address an AI | 1 | `spec/01-source-check.md` | 2 |
| Product Musts R-M1 to R-M12, extras, eval targets and "Not now" | 2 | `spec/02-compiled-spec.md` | 3 to 10 |

## Inputs that stay out of git

| Input | Why it stays out | What git holds in its place |
|---|---|---|
| Brief DOCX | It holds a real contact email and the full case text. Rule 1 of the hard rules allows only synthetic data. `.gitignore` lists `*.docx` | The SHA-256 and the marker counts in `spec/01-source-check.md`; short quotes in `spec/01-requirements.md` |
| The input pack | It is the sealed source of the build. No stage changes it, and the manifest proves it | The copied data, labels, thresholds, test hash, checklist and models file |
| `.env` | Rule 10 of the hard rules: keys come only from the environment | Nothing |

## Read the DOCX

Run these commands in the product repo. The first command prints counts and hashes for `spec/01-source-check.md`. The second prints the text for the session only: write no part of it to a tracked file.

```bash
uv run python scripts/brief_text.py --source-check "$PACK/brief/Case Tech Lead.docx"
uv run python scripts/brief_text.py --text "$PACK/brief/Case Tech Lead.docx"
```
