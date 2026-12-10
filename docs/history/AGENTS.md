---
description: "The records of the build: stage trail, plan, times, hours, core trace and work log."
tags: [agents, history]
timestamp: 2026-12-08T15:23:51Z
---

# history

**Bottom line:** this folder holds the records of the build. A record is not a living doc. Keep its measured facts as they are.

## Why

The owner wants the story of the build to stay: what each stage asked, what came out, how long it took. A record keeps the measured times, counts and failures of its time.

## How

| File | What it holds |
|---|---|
| `stages.md` | The prompt, the result, the failures and the cards of stages 1 to 10, and the work after the run |
| `plan.md` | The cards of stages 6 to 10 with requirement, files and dependencies |
| `timetable.md` | The planned and measured times of the stages, and the log of the events |
| `hours.md` | The measured hours and the total development time |
| `tools.md` | The tools of the build: job, approval status and evidence |
| `core-trace.md` | The trace of the core checks R-M1 to R-M10 to their tests |
| `ai-work-log.md` | Generated. The rows of the AI work log |
| `work-log.jsonl` | The source rows of the AI work log |

- **Rules:** keep each number, requirement ID, card ID and time of a record as it is. Add no new fact to a record.
- **Generated files:** `ai-work-log.md` and `work-log.jsonl` come from tools. Do not edit them by hand.
- **Opt-out:** only `ai-work-log.md` has a style-lint opt-out comment. The tool writes it, and the log holds quotes of the kit that the style lint cannot change.
- **Run:** `make worklog` renders `ai-work-log.md` from `work-log.jsonl`. `scripts/worklog_minutes.py --write` fills a missing time from the clock before the render.
- **Run:** `uv run python scripts/timelog.py --help` shows the time logger. It reads and writes the tables of `timetable.md`. Keep its headings and columns.
- **Tests:** `scripts/tests/test_timelog.py` proves the time logger.
- **Docs:** [CONTRIBUTING.md](../../CONTRIBUTING.md) for the flow of one card.
