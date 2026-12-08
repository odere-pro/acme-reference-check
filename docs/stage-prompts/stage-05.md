---
description: "Structured prompt of stage 5: write the contributor guide, the plan of stages 6 to 10, the system design and the test plan."
tags: [stage-prompt]
timestamp: 2026-12-08T15:29:15Z
---

# Stage 5: team, design and test plan

**Bottom line:** give each later card a design to follow and a test to meet.

## Goal

The repo holds the contributor guide, the plan of stages 6 to 10 and the test plan. It also holds the system design with each architecture decision record (ADR). Stages 6 and 7 build each card against this design and its outcome test.

## Context

- **Spec:** `spec/02-compiled-spec.md`, `spec/02-decisions.md`, `spec/03-regulations.md`, `spec/04-models.md`.
- **Stage 4 output:** the root `AGENTS.md`, `src/AGENTS.md`, the `Makefile`, `devkit.toml` and CI.
- **Pack:** `PACK/stages/05-team-design-test-plan.md`, `PACK/stages/00-outline.md` (stop points, cut order) and `PACK/eval/thresholds.yaml`.
- **Final decisions:** the build order S20 and the time limit of 10 s. The audit key `AUDIT_HMAC_KEY` has no default. Without it, the check exits 3.
- **Structure:** one top-level package per feature in `src/`: privacy, config, audit, bundle, rules, gateway, extract, validate, merge, pipeline and cli.

## Task

1. Write `CONTRIBUTING.md` (card S5-team): one card, one branch, one PR, test first, the PR body and the merge rule.
2. Add the context layers L0 to L4 and the kit parts to the root `AGENTS.md`.
3. Write `docs/history/plan.md` (card S5-design): the cards of stages 6 to 10 with ID, requirement, files and dependencies.
4. Add the stop points of minutes 45, 85 and 120 and the cut order of the outline to the plan.
5. Write the feature map in `src/AGENTS.md`: each feature, what it does, what it imports and how to add a feature.
6. Write `docs/system-design.md`: the pipeline and the fallback path in Mermaid, the model call, the prompt and the audit line.
7. Write the ADRs 0001 "rules decide, the model only extracts", 0002 "time limit of 10 s" and 0003 "feature packages".
8. Write `docs/test-plan.md` (card S5-tests): one outcome test per Must R-M1 to R-M10, and each failure path.
9. Copy the eval targets of R-M11 and R-M12 from `PACK/eval/thresholds.yaml` into the test plan.
10. Give the plan to the product manager and the design to the engineering manager. Each accepts or rejects.

## Constraints

- Give each card 1 requirement ID. Split the record check from the rules. Split the fallback and the audit wiring from the command line.
- Give a dependency to cards that touch one shared file, so that they run in different waves.
- Give each ADR the parts Context, Options, Decision and Consequences, in 60 lines or less.
- Name the audit fields: `ts`, `request_id`, `user`, `patient_ref`, `rules`, `prompt`, `model`, `route`, `degraded`, `n_findings`, `latency_ms`, `in_hash`, `out_hash`, `result`.
- Plan 10 or more tests with a failing or hanging model that expect `degraded: true`.
- Plan one test that plants personal data and proves that it never reaches the fake model.
- List the failure paths: model down, time-out, bad JSON, personal data in the input, injection text, empty input, missing audit key.
- From this stage on, each card is one PR. Merge it with a squash after green CI, a reviewer verdict and a compliance check with no FAIL.

## Roles and agents

| Step | Role, kit agent | Model |
|---|---|---|
| 1, 2 | Document author, `team-build:document-author` | Sonnet |
| 3 to 7 | Document author, `team-build:document-author` | Opus: the design and the decision records |
| 8, 9 | Document author, `team-build:document-author` | Sonnet |
| 10 | Product manager and engineering manager, `team-build:product-manager`, `team-build:engineering-manager` | Sonnet |
| Each PR | QA, `team-build:qa`: runs the gate and the acceptance commands | Haiku |

- **Parallel:** S5-team, S5-design and S5-tests share no file. They run at the same time, each in its own worktree and branch.
- **Review:** `house-rules:reviewer` gives one verdict on each PR diff.
- **Regulations:** `reg-check:compliance-officer` checks the S5-design PR: the model call, the prompt and the audit line.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note.

## Output

| File | Card |
|---|---|
| `CONTRIBUTING.md`, `AGENTS.md` | S5-team |
| `docs/history/plan.md`, `src/AGENTS.md`, `docs/system-design.md` | S5-design |
| `docs/adr/0001-rules-decide-model-extracts.md`, `docs/adr/0002-model-time-limit-10s.md`, `docs/adr/0003-feature-packages.md` | S5-design |
| `docs/test-plan.md` | S5-tests |

## Acceptance commands

```bash
make check
make docs
for f in docs/adr/*.md; do test "$(wc -l < "$f")" -le 60 || exit 1; done
test "$(grep -oE 'R-M[0-9]+' docs/test-plan.md | sort -u | wc -l | tr -d ' ')" -ge 10
```
