---
description: "The plan of the 11 stages with the planned and measured times, and the log of the times."
tags: [plan, history]
timestamp: 2026-12-08T15:15:41Z
---

# Timetable

**Bottom line:** the run has 11 stages, 0 to 10. The plan is 240 min: 5 min preflight, 80 min preparation (stages 1 to 5) and 155 min timed build (stages 6 to 10). The box of the timed build is 180 min with 25 min of buffer. All planned values are expected, not measured. They come from the column "Box (expected)" of `stages/00-outline.md` of the input pack. The clock of the timed build starts at stage 6.

| Field | Value |
|---|---|
| Start, End, Measured | The time logger `scripts/timelog.py` fills them from the system clock in UTC. A model never writes a time |
| Stages 1 to 3 | They start before the logger exists. The workflow keeps their timestamps in `PROGRESS.md`, outside this repo. `timelog.py import-progress` copied them in |

## Stages

| Stage | Name | Planned (min) | Start | End | Measured (min) |
|---|---|---:|---|---|---:|
| 0 | Preflight | 5 | | | |
| 1 | Brief to requirements | 15 | 2026-12-08T15:01:42Z | 2026-12-08T15:09:41Z | 8.0 |
| 2 | Compiled spec | 10 | 2026-12-08T15:10:08Z | 2026-12-08T15:12:40Z | 2.5 |
| 3 | Regulations, models, timetable | 15 | 2026-12-08T15:12:48Z | 2026-12-08T15:15:58Z | 3.2 |
| 4 | Repo, harness, CI | 20 | | | |
| 5 | Team DX, design, test plan | 20 | | | |
| 6 | Data and foundations | 35 | | | |
| 7 | Core checks | 45 | | | |
| 8 | Eval and one fix | 30 | | | |
| 9 | Architecture, guardrails, slides, demo | 30 | | | |
| 10 | Log, hours, release | 15 | | | |

## Totals

| Part | Stages | Planned (min) | Measured (min) |
|---|---|---:|---:|
| Preflight | 0 | 5 | |
| Preparation | 1 to 5 | 80 | |
| Timed build | 6 to 10 | 155 | |
| Buffer | | 25 | |
| Box | 6 to 10 plus buffer | 180 | |

## Stop points

| At minute of the timed build | Check | If not met |
|---:|---|---|
| 45 | Data and foundations merged (end of stage 6) | Cut the next item of the cut order |
| 85 | The CLI runs on one bundle (end of stage 7) | Cut the next item of the cut order |
| 120 | The eval ran (end of stage 8) | Cut the next item of the cut order |

Cut order: page, model ladder, second specialty, HL7. Never cut: eval, one failure, fallback, work log.
