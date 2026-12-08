---
description: "Structured prompt of stage 3: write the regulation map, the model choice with fallback chains and the timetable with the planned minutes."
tags: [stage-prompt]
timestamp: 2026-12-08T15:14:07Z
---

# Stage 3: regulations, models and timetable

**Bottom line:** fix the rules, the model chain and the time plan before the harness wires them in.

## Goal

The repo holds the regulation map, the declared regulations, the model choice with fallback and the planned minutes of each stage. Stage 4 wires `spec/regulations.yaml` and `models.yaml` into the gate, and its time logger fills the timetable.

## Context

- **Stage 2 output:** `spec/02-compiled-spec.md` and `spec/02-decisions.md`.
- **Pack:** `PACK/regulations/` (map, declared regulations, profile, red lines), `PACK/models/` (models file and comparison), `PACK/eval/thresholds.yaml`.
- **Stage spec:** `PACK/stages/03-regulations-models-timetable.md`. The planned minutes are in `PACK/stages/00-outline.md`.
- **Final decisions:** the default model is `local/gemma4:e4b-mlx`. It passed each threshold, costs 0 per call and keeps the data on the machine.
- **Expected router result:** `gdpr`, `pdl` and `ai-act` apply. `mdr` is a scope guard. `ehds` and `nis2` are limited or indirect.

## Task

1. Copy the values of the profile, the declared regulations and the red lines from the pack (card S3-reg).
2. Write `spec/03-regulations.md`: one row per regulation with status, applies, why, design answer, prototype proof and source row.
3. Add the Musts that answer the rules, the hazards, the red lines and "What the checks can say".
4. Copy `models.yaml` from the pack without a change (card S3-models).
5. Write `spec/04-models.md`: the default model, the fixed settings, the chains with fallback and the data rules.
6. Add one table per model: route, data residence, licence, price and each threshold with its value and source.
7. Write `docs/history/timetable.md` (card S3-time): one row per stage 0 to 10, with the planned minutes.

## Constraints

- Never write "compliant". Write "no violations found by these N checks" and "Confirm with QA/RA".
- Give each profile field a value and its evidence. Without evidence, write `unknown`.
- Keep the line pointers of `spec/regulation-profile.yaml` correct. They cite lines of Markdown files.
- Name no model in code. Code reads `models.yaml`.
- Give each chain its fallback causes: an error, a time-out of 10 s and a bad schema. A rules-only result is last.
- Use fixed model settings: temperature 0, `openai_reasoning_effort: none`, a closed output schema, no tools, no content in traces.
- Mark a value that the pack does not hold as `expected`. Use cloud routes for synthetic data only.
- Leave the columns Start, End and Measured of the timetable empty. The time logger of stage 4 fills them.

## Roles and agents

| Step | Role, kit agent | Model |
|---|---|---|
| 1 to 3 | Document author, `team-build:document-author` | Opus: a regulation claim carries risk |
| 4 to 6 | Document author, `team-build:document-author` | Sonnet |
| 7 | Document author, `team-build:document-author` | Sonnet |
| Each card | QA, `team-build:qa`: runs the acceptance commands | Haiku |

- **Parallel:** S3-reg, S3-models and S3-time share no file. They run at the same time, each in its own worktree.
- **Review:** `house-rules:reviewer` gives one verdict on each local diff.
- **Regulations:** `reg-check:compliance-officer` reads the S3-reg diff. Load the `reg-check:<id>` skill of each regulation that applies.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note.

## Output

| File | Card |
|---|---|
| `spec/03-regulations.md`, `spec/regulations.yaml`, `spec/regulation-profile.yaml` | S3-reg |
| `spec/04-models.md`, `models.yaml` | S3-models |
| `docs/history/timetable.md` | S3-time |

## Acceptance commands

```bash
uv run python scripts/spec_lint.py --ids spec/03-regulations.md
uv run python -c "import sys, yaml; [yaml.safe_load(open(f)) for f in sys.argv[1:]]" spec/regulation-profile.yaml spec/regulations.yaml models.yaml
test "$(grep -ci compliant spec/03-regulations.md)" = 0
grep -q 'local/gemma4:e4b-mlx' spec/04-models.md
```
