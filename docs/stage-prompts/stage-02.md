---
description: "Structured prompt of stage 2: write the compiled spec with the chosen use case, the 17 decisions, the Musts R-M1 to R-M12 and the extras."
tags: [stage-prompt]
timestamp: 2026-12-08T15:09:53Z
---

# Stage 2: compiled spec

**Bottom line:** write one spec with no open value. Each later card traces to one of its requirement IDs.

## Goal

The repo holds one compiled spec: the chosen use case, the intended purpose, the product Musts and the extras with their cut tags. It also holds the 17 decided values. Each later card traces to an R- ID, and no stage stops for an owner value.

## Context

- **Stage 1 output:** `spec/01-requirements.md` with the brief IDs, and `scripts/spec_lint.py`.
- **Pack:** `PACK/use-case/03-recommendation.md` (scores), `PACK/decisions/10-decide-before-build.md` (decisions S2 to S22), `PACK/decisions/2-requirements.md` (cross-check), `PACK/regulations/regulations.yaml` (intended purpose).
- **Stage spec:** `PACK/stages/02-compiled-spec.md`, with the table of R-M1 to R-M12.
- **Final decisions:** the referral check is the use case. The model time limit is 10 s. The build order is S20. A failed threshold is the honest result (S22).
- **Intended purpose:** the tool checks a draft referral against documented requirements and lists the missing elements. It suggests no diagnosis, test, urgency or treatment. QA/RA confirms it.

## Task

1. Write the failing tests. Then add the mode `--decisions` to `scripts/spec_lint.py` (card S2-lint).
2. Make the mode exit 1 when a table with a Decision column has an empty cell.
3. Write `spec/02-decisions.md` (card S2-dec): 17 rows, each with its question and the decision of the pack.
4. Keep each `[Assumption]` mark of the pack.
5. Write `spec/02-compiled-spec.md` (card S2-spec): both use cases with their scores, and the choice.
6. Copy the intended purpose word for word from the pack. Add the core technical problem and the riskiest assumption.
7. Write R-M1 to R-M12 and R-S1 to R-S3. Give each row its `B-` IDs and a Verify value.
8. Put the Verify column last in the table of the Musts. The kit command `make verify` reads it there.
9. Add the eval targets, the "Not now" list and a trace check.
10. Give the trace to the product manager, who accepts or rejects it.

## Constraints

- Copy each value from the pack. Do not invent a requirement or a decision.
- Give each extra its cut tag: `page` (R-S1), `model-ladder` (R-S2) and `second-specialty` (R-S3).
- Put HL7 lab parsing on the "Not now" list with the cut tag `hl7`. Put no advice on tests or diagnosis in scope.
- Write the riskiest assumption: the model tells absent, missing and implied text apart. The eval tests it.
- Keep the file name `spec/02-compiled-spec.md`. Stage 4 names it in `devkit.toml` for the regulation check and the work log.
- Keep each brief quote at 12 words or less, with `[Brief]`.
- Make local commits only.

## Roles and agents

| Step | Role, kit agent | Model |
|---|---|---|
| 1, 2 | Developer, `team-build:developer` | Sonnet |
| 3, 4 | Document author, `team-build:document-author` | Sonnet: a copy job |
| 5 to 9 | Document author, `team-build:document-author` | Opus: the choice and the trace |
| 10 | Product manager, `team-build:product-manager` | Sonnet |
| Each card | QA, `team-build:qa`: runs the acceptance commands | Haiku |

- **Parallel:** S2-lint and S2-dec share no file, so they run at the same time. S2-spec starts after S2-dec.
- **Review:** `house-rules:reviewer` gives one verdict on each local diff. The product manager accepts the trace: each R- ID points to a brief ID.
- **Regulations:** no regulation check yet. Stage 3 maps the regulations.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note.

## Output

| File | Card |
|---|---|
| `scripts/spec_lint.py`, `scripts/tests/test_spec_lint.py` | S2-lint |
| `spec/02-decisions.md` | S2-dec |
| `spec/02-compiled-spec.md` | S2-spec |

## Acceptance commands

```bash
uv run python scripts/spec_lint.py --ids spec/02-compiled-spec.md
uv run python scripts/spec_lint.py --decisions spec/02-decisions.md
uv run pytest scripts -q
test "$(grep -cE '^\| S[0-9]+ ' spec/02-decisions.md)" = 17
test "$(grep -oE '^\| R-M[0-9]+ ' spec/02-compiled-spec.md | sort -u | wc -l | tr -d ' ')" = 12
```
