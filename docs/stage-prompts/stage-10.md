---
description: "Structured prompt of stage 10: render the AI work log, write one honest hours total, the measured timetable, the stage trail and the release."
tags: [stage-prompt]
timestamp: 2026-12-08T21:31:57Z
---

# Stage 10: log, hours and release

**Bottom line:** deliver what the brief asks for: the presentation, the AI work log, the repo with the eval and one honest hours total.

## Goal

The repo holds the rendered AI work log, the measured hours, the measured timetable, the stage trail and the changelog. The tag `v1.0.0` marks the delivery.

## Context

- **Stage 9 output:** `docs/presentation/slides.md`, `docs/guardrails.md` and `docs/architecture.md`.
- **Logs:** `docs/history/work-log.jsonl` (one row per card), `docs/history/timetable.md`, and `PROGRESS.md` outside the repo.
- **Brief deliverables:** `spec/01-requirements.md`, "Deliverables", and the hours demand `B-M43`.
- **Stage spec:** `PACK/stages/10-log-hours-release.md`.
- **Final decisions:** the box of the build is 180 min. Code measures each number, and nobody types a time.

## Task

1. Run `make worklog-status` (card S10-log). If the build clock shows 0 min, report it and go on.
2. Run `make worklog`. It renders `docs/history/ai-work-log.md` from `docs/history/work-log.jsonl`.
3. Check that the log has the sections "Where AI was wrong", "What I did not let AI do", "Reflection" and "Hours".
4. Write the reflection from the rows that hold `AI_WRONG`. Mark it `[AI draft]` for the owner.
5. Fill the column Measured of `docs/history/timetable.md` from the time logger.
6. Write `docs/history/hours.md`: preparation, build and total, each from a command, and the table "Expected against measured".
7. Write the stage trail in `docs/history/stages.md`: the prompt, the result, the failures and the PRs of each stage.
8. Check each deliverable of `spec/01-requirements.md` against the repo. Report each gap in the stage summary.
9. Write `CHANGELOG.md` for `v1.0.0` (card S10-release): one line per stage, with its PR numbers and its cuts.
10. Merge the last PR. Then tag `v1.0.0` on `main` and push the tag.

## Constraints

- Do not invent minutes. A work-log row holds card effort. Parallel pods overlap, so the total uses the clock.
- State the box of 180 min. If the build is longer, say so on slide 10.
- Keep the style-lint opt-out line only in the generated `docs/history/ai-work-log.md`.
- Write the stage trail in `docs/history/`, never in a folder named `prompts`. The regulation check reads each file in such a folder as a product prompt.
- Track no `.docx` file, no `.env` file, no private key and no `.pem` file.
- Add no AI attribution line to the changelog, a commit or the tag.

## Roles and agents

| Step | Role, kit agent | Model |
|---|---|---|
| 1, 2, 5 | Runner or QA: runs the work-log and time-logger commands | Haiku |
| 3, 4, 6, 7 | Document author, `team-build:document-author` | Sonnet |
| 8 | Product manager, `team-build:product-manager` | Sonnet |
| 9, 10 | Document author, `team-build:document-author`. The owner approves the release | Sonnet |
| Each PR | QA, `team-build:qa`: runs the gate and the acceptance commands | Haiku |

- **Parallel:** none. S10-release starts after S10-log is merged.
- **Review:** `house-rules:reviewer` gives one verdict on each PR.
- **Regulations:** `reg-check:compliance-officer` runs `make regcheck REG=all` on the release commit. The result has no FAIL row.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note.

## Output

| File | Card |
|---|---|
| `docs/history/ai-work-log.md`, `docs/history/work-log.jsonl` | S10-log |
| `docs/history/timetable.md`, `docs/history/hours.md`, `docs/history/stages.md` | S10-log |
| `docs/presentation/slides.md`: the hours on slide 10 | S10-log |
| `CHANGELOG.md` and the tag `v1.0.0` | S10-release |

## Acceptance commands

```bash
make worklog-status
make check
make pii-scan
make secrets
test "$(git ls-files | grep -ciE '\.docx$|(^|/)\.env$|id_rsa|\.pem$')" = 0
git rev-parse --verify --quiet refs/tags/v1.0.0
```
