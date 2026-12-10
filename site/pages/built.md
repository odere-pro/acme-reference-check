---
description: "The site page of how the prototype was built: the hours, the timeline, the tools, where AI was wrong and what AI did not do."
tags: [presentation, history]
timestamp: 2026-12-10T15:00:00Z
---

# How I built it

A spec, a kit of rules and agent sessions built the prototype in 10 timed stages. Code measured each time.

## Hours

Each bar is active time: the minutes when a person or an agent worked. Waits for a person and nights do not count. A script measured each value from the session logs.

{{hours}}

| Part | Days | What it covered |
|---|---|---|
| 1 Before the build, out of the scope | 8 Dec | The kit plugins and the evals of their skills, in `agentic-dev-kit`. A lower limit: only some logs are on this computer |
| 2 The timed build | 8 Dec | Stages 1 to 10, in a box of 3h: the spec, the code, the tests, the eval and the docs |
| 3 After the run | 8 and 9 Dec | The checks, the real-model eval, a QA agent and the docs |

## Timeline

Each stage of the timed build has 2 bars.

- **Planned:** the time that the plan gave the stage, before the build started.
- **Measured:** the time from the start to the end of the stage, read from the system clock. After a restart, it is the last run only.

{{timeline}}

### Minutes for each card

{{cards}}

## Tools

- **Claude Code:** read each stage prompt, wrote the tests first, then the code, and merged after a green CI.
- **Sub-agents:** did research, checks and QA in parallel.
- **The local model:** found text and gave quotes. Code checked each quote.
- **Kit hooks and lints:** stopped PII, secrets and calls outside the gateway, and checked STE.
- **mypy, ruff, pytest, gh and gitleaks:** types, lints, tests, PRs and the secret scan.

## Where AI was wrong

- It wrote PR counts that no command measured. A review against `gh` caught it.
- It fixed the injection for one wording only. A test with other wordings caught it.
- It called the AI Gateway the only exit while the config allowed another host.
- It read a CI failure rate of 0 as proof of quality. A mutation score now measures the tests.
- It put a phone-shaped string in test code. The privacy hook blocked it.

## What I did not let AI do

- Set the labels, the test split or the thresholds.
- Change the frozen hash of the test set.
- Approve its own work or give a reviewer verdict.
- Decide the intended purpose or the release.
- Write a time. A script reads each time from the clock.

## The full AI work log

{{worklog}}

## Read more

- [The hours and how code measured them](../../docs/history/hours.md)
- [The AI work log, each row](../../docs/history/ai-work-log.md)
- [The tools and their approval](../../docs/history/tools.md)
