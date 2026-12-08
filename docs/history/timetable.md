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
| 4 | Repo, harness, CI | 20 | 2026-12-08T15:16:04Z | 2026-12-08T15:25:29Z | 9.4 |
| 5 | Team DX, design, test plan | 20 | 2026-12-08T15:25:36Z | 2026-12-08T15:33:01Z | 7.4 |
| 6 | Data and foundations | 35 | 2026-12-08T19:48:38Z | 2026-12-08T19:53:43Z | 5.1 |
| 7 | Core checks | 45 | 2026-12-08T20:35:08Z | 2026-12-08T20:37:15Z | 2.1 |
| 8 | Eval and one fix | 30 | 2026-12-08T20:37:24Z | 2026-12-08T20:57:15Z | 19.9 |
| 9 | Architecture, guardrails, slides, demo | 30 | 2026-12-08T20:57:26Z | 2026-12-08T21:19:55Z | 22.5 |
| 10 | Log, hours, release | 15 | 2026-12-08T21:20:05Z | 2026-12-08T21:43:18Z | 23.2 |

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

## Log

The time logger adds one row for each event. Clock (min) counts from `make worklog-start`.

| Time (UTC) | Event | Stage or card | Clock (min) |
|---|---|---|---:|
| 2026-12-08T15:25:36Z | stage-start | 5 | |
| 2026-12-08T15:33:01Z | stage-end | 5 | |
| 2026-12-08T15:33:13Z | stage-start | 6 | 0 |
| 2026-12-08T15:36:12Z | card-end | S6-data | 3 |
| 2026-12-08T15:37:41Z | card-end | S6-mask | 4 |
| 2026-12-08T15:38:59Z | card-end | S6-audit | 5 |
| 2026-12-08T15:41:38Z | card-end | S6-config | 8 |
| 2026-12-08T15:46:35Z | card-end | S6-gateway | 13 |
| 2026-12-08T15:49:29Z | card-end | S6-trace | 16 |
| 2026-12-08T19:48:38Z | stage-start | 6 | 255 |
| 2026-12-08T19:52:24Z | card-end | S6-hash | 259 |
| 2026-12-08T19:52:24Z | stage-end | 6 | 259 |
| 2026-12-08T19:53:43Z | stage-end | 6 | 260 |
| 2026-12-08T19:53:51Z | stage-start | 7 | 260 |
| 2026-12-08T19:58:53Z | card-end | S7-bundle | 265 |
| 2026-12-08T20:00:21Z | card-end | S7-rules | 267 |
| 2026-12-08T20:04:56Z | card-end | S7-extract | 271 |
| 2026-12-08T20:07:15Z | card-end | S7-record | 274 |
| 2026-12-08T20:09:33Z | card-end | S7-validate | 276 |
| 2026-12-08T20:11:49Z | card-end | S7-merge | 278 |
| 2026-12-08T20:14:58Z | card-end | S7-cli | 281 |
| 2026-12-08T20:17:30Z | card-end | S7-fallback | 284 |
| 2026-12-08T20:20:57Z | card-end | S7-audit-wire | 287 |
| 2026-12-08T20:22:59Z | card-end | S7-outcome | 289 |
| 2026-12-08T20:26:39Z | card-end | S7-regcheck | 293 |
| 2026-12-08T20:29:41Z | card-end | S7-trace | 296 |
| 2026-12-08T20:29:41Z | stage-end | 7 | 296 |
| 2026-12-08T20:35:08Z | stage-start | 7 | 301 |
| 2026-12-08T20:36:23Z | stage-end | 7 | 303 |
| 2026-12-08T20:37:15Z | stage-end | 7 | 304 |
| 2026-12-08T20:37:24Z | stage-start | 8 | 304 |
| 2026-12-08T20:43:09Z | card-end | S8-adapter | 309 |
| 2026-12-08T20:47:33Z | card-end | S8-run1 | 314 |
| 2026-12-08T20:49:47Z | card-end | S8-fix | 316 |
| 2026-12-08T20:53:13Z | card-end | S8-run2 | 320 |
| 2026-12-08T20:56:17Z | card-end | S8-evidence | 323 |
| 2026-12-08T20:56:40Z | stage-end | 8 | 323 |
| 2026-12-08T20:57:15Z | stage-end | 8 | 324 |
| 2026-12-08T20:57:26Z | stage-start | 9 | 324 |
| 2026-12-08T21:19:55Z | stage-end | 9 | 346 |
| 2026-12-08T21:20:05Z | stage-start | 10 | 346 |
| 2026-12-08T21:39:07Z | stage-end | 10 | 365 |
| 2026-12-08T21:43:18Z | stage-end | 10 | 370 |
