---
description: "The measured hours of the build: preparation, active build and the total with the work after the run."
tags: [hours, history]
timestamp: 2026-12-08T21:33:57Z
---

# Hours

**Bottom line:** the reported total of the timed build is 177 min: stages 1 to 10, with the main session and the agents. The work after the run and the work after the first review are on their own lines. They are not part of the box of about 3 hours. The 90 min of `make worklog-status` is the main-session clock, with no agent time. Code measured each number.

| Field | Value |
|---|---|
| Card | S10-log |
| Date | 2026-12-08 |
| Box of the timed build | 180 min |
| Record rule | Each value comes from a command. The minutes in the work-log rows are card effort and are not part of the total |

## The timed build

Reported total: 177 min for the timed build, stages 1 to 10. Command: `scripts/session_time.py --split 2026-12-08T21:44:00Z`, row "The run".

| Line | Active (min) | In the box of 180 min |
|---|---:|---|
| The timed build, stages 1 to 10 | 177.0 | Yes |
| After the run, before the first review: checks, real-model tests, eval, QA agent, docs, tag | 19.4 | No |
| After the first review: the cards of the criteria plan | See the last section | No |

## Main-session clock, no agent time

| Part | Minutes | Command | How the command measures |
|---|---:|---|---|
| Preparation | 30 | `make worklog-status` (line `prep`) | Active minutes in the Claude session logs of this repo before `make worklog-start`. `devkit-worklog sessions --record` stored the value |
| Build | 60 | `make worklog-status` (line `build`) | Active minutes from the last `make worklog-start` on. A gap of more than 20 min is idle time and does not count |
| Total, main-session clock, no agent time | 90 | `make worklog-status` (line `total`) | Preparation plus build. Agent time is not in this number |

## Cross-checks

| Check | Minutes | Command |
|---|---:|---|
| Preparation from the time logger, stages 1 to 5 | 30.5 | `awk -F'\|' '$2+0>=1 && $2+0<=5 && $7+0>0 {s+=$7} END {print s}' docs/history/timetable.md` |
| Wall clock of the build at the start of stage 10 | 346 | The Clock column of the last `stage-start 10` row in `docs/history/timetable.md` |

- The wall clock of the build is 346 min. It counts the stop of about 4 hours between the first and the second start of stage 6. The stop points use the wall clock. Thus the runner cut the page, the model ladder and the second specialty.
- At the end of the run, only 6 rows of the work log had minutes, a sum of 16 min. Nobody guessed the other rows.
- On 2026-12-10, `scripts/worklog_minutes.py` measured 24 more rows from the clock. A card ends at its `card-end` event in `docs/history/timetable.md`, or else at the time of its merge commit. A card starts at the end of the card before it, or at the last stage start. For the 6 rows with minutes, the clock gives the same values.
- Now 30 of 36 rows have minutes, a sum of 114 min. The 6 rows without minutes are the records of AI errors of card `ENGI-4`, from 2026-12-09. They are findings, not timed work.
- The "Hours" part of `docs/history/ai-work-log.md` comes from the kit and is not a source. Its build line counts the session logs from the start of the clock to the day of the render, because nobody stopped the clock. The reported total is in "The timed build" above.

## Work before the build, out of the scope

Before the timed build, the owner chose the model on synthetic data, and built the skills and their evals. This work took 555 min (9 h 15 min) of active time, from 2026-12-01 to 2026-12-09. It is not part of the box of 180 min. Measured on 2026-12-10.

| Repo | What the work made | Active (min) |
|---|---|---:|
| hrm-playground | The benchmark of 21 models on synthetic data, the model chains, the agent team and the skill evals in `claude-evals/` | 546 |
| agentic-dev-kit | The kit plugins and the evals of their skills | 13 |
| **Both, overlap counted once** | | **555** |

- The method: code adds each gap of 5 min or less between 2 events of the person or the model. A longer gap is a wait.
- The turn method of the timed build gives 2990 min for the same logs. A loop that waits inside one turn counts as work there. Thus the 5-min method is the reported value for this part.
- The kit has 42 commits on 2026-12-08, and only 13 min of logs on this computer. The other sessions of the kit have no log here. Thus 555 min is a lower limit.

The command:

```bash
uv run python scripts/session_time.py --gap-cap 5 --logs ~/.claude/projects/-Users-<name>-Git-cgm-case-study --logs ~/.claude/projects/-Users-<name>-Git-agentic-dev-kit--claude-worktrees-<name-of-worktree>
```

Give one `--logs` for each folder of the 2 repos that has a session log. The repo hrm-playground has the local folder name `cgm-case-study`.

## Expected against measured

The Measured column comes from the time logger, `scripts/timelog.py`. The span column comes from the log rows of `docs/history/timetable.md`: from the first `stage-start` to the last `stage-end` of the stage.

| Stage | Name | Expected (min) | Measured (min) | Span in the log (min) |
|---|---|---:|---:|---:|
| 0 | Preflight | 5 | not logged | not logged |
| 1 | Brief to requirements | 15 | 8.0 | no log rows |
| 2 | Compiled spec | 10 | 2.5 | no log rows |
| 3 | Regulations, models, timetable | 15 | 3.2 | no log rows |
| 4 | Repo, harness, CI | 20 | 9.4 | no log rows |
| 5 | Team DX, design, test plan | 20 | 7.4 | 7.4 |
| 6 | Data and foundations | 35 | 5.1 | 260.5 |
| 7 | Core checks | 45 | 2.1 | 43.4 |
| 8 | Eval and one fix | 30 | 19.9 | 19.9 |
| 9 | Architecture, guardrails, slides, demo | 30 | 22.5 | 22.5 |
| 10 | Log, hours, release | 15 | 23.2 | 23.2 |

- Stages 1 to 4 have times from the runner file `PROGRESS.md`. `timelog.py import-progress` copied them.
- The Measured value of stages 6 and 7 is the last run of the stage only. The runner started these stages again after a failed acceptance command. The span column shows the full time with the restarts.
- Stage 0 has no time, because the time logger did not exist then.
- Stage 10 has 2 `stage-end` rows, at 21:39 and at 21:43. This table uses the last row, as `docs/history/timetable.md` does. An older copy of this table used the first row and gave 19.0 min.

## Total development time, with the work after the run

The total development time is 196 min (3 h 16 min) of active work. The wall clock was 1137 min (18 h 57 min). The other 941 min were waits for a person and the night. Measured on 2026-12-09.

| Part | Active (min) |
|---|---:|
| The run, stages 1 to 10 (to 2026-12-08T21:44Z) | 177.0 |
| After the run: checks, real-model tests, eval, QA agent, docs, tag | 19.4 |
| **Total** | **196.4** |
| Of this: turns of the main session | 27.5 |
| Of this: agents and workflows (81 agent logs) | 174.5 |

The command:

```bash
uv run python scripts/session_time.py --logs ~/.claude/projects/-Users-<name>-git-acme-reference-check --split 2026-12-08T21:44:00Z
```

How the script measures:

- A turn of the main session starts at a message and ends at the last assistant event or tool result before the next message.
- An agent log counts from its first event to its last event.
- Overlapping intervals count once. A gap with no turn and no agent is a wait. It does not count.

This total differs from the 90 min above for 3 reasons:

- It counts the agent time of the workflows. `make worklog-status` counts the active minutes of the session logs with a 20-min idle rule.
- It includes the work after stage 10.
- It does not include the setup session (preflight and runner fixes). Its log is in a folder that the stage sessions must not read.

## Builds

The product was built 2 times. This repo holds the second build only.

| Build | Where | In the hours |
|---|---|---|
| 1, the first prototype | A separate case-study workspace, before this repo | No. Its time is not measured here |
| 2, the timed build | This repo: a clean-room build from a rebuild pack, stages 1 to 10 | Yes. It is the reported total |

The reported total counts the main session and the agents of build 2. It does not count build 1, the setup session or the work after the first review.

## After the first review

This work is not part of the timed build. It is the work of the criteria plan, after the first review of v1.0.0, on 2026-12-09 and later.

| Part | Active (min) | Command |
|---|---:|---|
| The injection fix of 2026-12-09, 3 commits | Not measured | The session logs are not on this machine. Nobody guessed a value |
| The cards of the criteria plan: plan and Wave 1 | 22.4 | `scripts/session_time.py --logs <logs>/...-worktrees-interesting-bartik-c43c33` |
| The cards of the criteria plan: a side session on 2026-12-09, 22:14 to 22:51 UTC | 30.8 | `scripts/session_time.py --logs <logs>/...-worktrees-eager-morse-b00d76` |
| The cards of the criteria plan: a check of the EVAL-6 branch | 0.4 | `scripts/session_time.py --logs <logs>/...-worktrees-distracted-hertz-93d568` |
| The cards of the criteria plan: EVAL-6 to DEL-6, the merge and the site fix | 36.8 | `scripts/session_time.py --logs <logs>/...-worktrees-trusting-zhukovsky-1e7a7d` |
| **Total of the criteria plan** | **90.4** | The sum of the 4 rows above. The waits for a person are not in the total |
