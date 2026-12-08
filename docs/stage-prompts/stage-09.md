---
description: "Structured prompt of stage 9: write the architecture, the regulation result, the guardrails, the demo script and the 12 slides from measured numbers."
tags: [stage-prompt]
timestamp: 2026-12-08T21:01:43Z
---

# Stage 9: architecture, guardrails, slides and demo

**Bottom line:** write parts 3 and 5 of the presentation, the 12 slides and the demo, with numbers from this repo.

## Goal

The repo holds the architecture with measured non-functional requirements (NFR), the regulation result, the guardrails with baselines, the demo script and the 12 slides. Stage 10 delivers them with the work log and the hours.

## Context

- **Stage 8 output:** `eval/evidence.md`, `eval/RESULTS.md` and `eval/calls.jsonl`.
- **Design and code:** `docs/system-design.md`, `models.yaml` and the features in `src/`.
- **Brief facts:** `spec/01-requirements.md` gives the 5 presentation parts of 3, 10, 7, 4 and 6 min, and the 4 team situations `B-M35` to `B-M38`.
- **Stage spec:** `PACK/stages/09-architecture-slides-demo.md`, with the guardrail table, the demo steps and the slide table.
- **Final decisions:** the target of the p95 latency is 2 s. The cost per call comes from tokens and prices.

## Task

1. Write `docs/architecture.md` (card S9-arch): the diagram, the data flow, the integration, the logs, the link to decision record 0001 and the NFR table.
2. Add "Test, release, monitor" and the 5 changed assumptions to the architecture.
3. Build `eval/cost.py` test first: tokens from `eval/calls.jsonl` and prices from `models.yaml`.
4. Write `docs/regulations-result.md`: one row per regulation with the counts of `make regcheck REG=all`.
5. Run each guardrail check and save its log as `out/gate-<name>.log` (card S9-guard).
6. Write `docs/guardrails.md`: each guardrail with its measured number, and the 4 team situations with "do" and "worked if".
7. Write `docs/presentation/demo.md`. Build `scripts/demo_check.sh` test first, with the target `make demo-check` (card S9-demo).
8. Add the modes `--sources` and `--slides` to `scripts/spec_lint.py` test first (card S9-slides).
9. Write `docs/presentation/slides.md`: 12 slides, each with a `Source:` line and speaker notes.

## Constraints

- Give each NFR row a Source cell with an existing path or the word `expected`. Give availability no number without a measurement.
- Compare the p95 latency of `eval/RESULTS.md` with the target of 2 s.
- Never write "compliant". Write "Confirm with QA/RA".
- Give each slide 3 bullets at most and speaker notes of 4 sentences at most. The notes add up to 30 min.
- Show each failed number. Do not round a fail into a pass.
- Run the demo steps with the fake model in CI. Warm the local model before the talk.
- If a gate cannot run, write its exit code and the cause. Examples are a missing mutation setup and a missing AI inventory file.
- Mark a signal that only a team can give, for example a survey, as "needs the team".

## Roles and agents

| Step | Role, kit agent | Model |
|---|---|---|
| 1, 2, 4 | Document author, `team-build:document-author` | Opus: the architecture and the regulation claims |
| 3 | Developer, `team-build:developer` | Sonnet |
| 5 | QA, `team-build:qa`: runs the gate checks and saves the logs | Haiku |
| 6 | Document author, `team-build:document-author` | Sonnet |
| 7 | Developer, `team-build:developer` | Sonnet |
| 8, 9 | Developer and document author | Sonnet |
| Each PR | QA, `team-build:qa`: runs the gate and the acceptance commands | Haiku |

- **Parallel:** S9-arch, S9-guard and S9-demo share no file, so they run at the same time. S9-slides starts after all 3 are merged.
- **Review:** `house-rules:reviewer` gives one verdict on each PR.
- **Regulations:** `reg-check:compliance-officer` checks the S9-arch PR: the regulation result and the data flow.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note.

## Output

| File | Card |
|---|---|
| `docs/architecture.md`, `docs/regulations-result.md`, `eval/cost.py`, `eval/tests/test_cost.py` | S9-arch |
| `docs/guardrails.md` | S9-guard |
| `docs/presentation/demo.md`, `scripts/demo_check.sh`, `scripts/tests/test_demo_check.py`, `Makefile` | S9-demo |
| `docs/presentation/slides.md`, `scripts/spec_lint.py`, `scripts/tests/test_spec_lint.py` | S9-slides |

## Acceptance commands

```bash
make check
uv run python scripts/spec_lint.py --sources docs/architecture.md
uv run python scripts/spec_lint.py --slides docs/presentation/slides.md
make demo-check
test "$(grep -ci compliant docs/regulations-result.md)" = 0
```
