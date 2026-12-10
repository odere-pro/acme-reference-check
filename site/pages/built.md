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
| 4 The presentation | 10 Dec | The presentation and this site. The owner gives this time. No command measured it |

## Timeline

Each stage of the timed build has 2 bars.

- **Planned:** the time that the plan gave the stage, before the build started.
- **Measured:** the time from the start to the end of the stage, read from the system clock. After a restart, it is the last run only.

{{timeline}}

### AI work log for each card

The time of a card goes from the end of the card before it to the first end of the card. Thus each time is a lower limit. It does not count the parallel agent time, the merges, the CI waits or the rounds after the first end.

Stages 6 and 7 ran again after a failed check. The cards that ended before the re-run show "+ re-run". Nobody measured the time of the re-run. The measured total of the build is in the Hours chart.

{{cards}}

## Tools

- **Claude Code:** read each stage prompt, wrote the tests first, then the code, and merged after a green CI.
- **Sub-agents:** did research, checks and QA in parallel.
- **The local model:** found text and gave quotes. Code checked each quote.
- **Kit hooks and lints:** stopped PII, secrets and calls outside the gateway, and checked STE.
- **mypy, ruff, pytest, gh and gitleaks:** types, lints, tests, PRs and the secret scan.

## Where AI was wrong

- **It skipped the hard parts:** the first code had no observability, no logs and little error handling. Later cards added the audit line, the alerts and the error codes.
- **It made up facts:** it wrote PR counts that no command measured. A review against `gh` caught it.
- **It drifted from the prompt:** in long sessions it left the stage prompt and did other work. The stage cards and the review brought it back.
- **It fixed too little:** it fixed the injection for one wording only. A test with other wordings caught it.
- **It broke a rule:** it put a phone-shaped string in test code. The privacy hook blocked it.

## What I did not let AI do

- **Write a time:** a script reads each time from the clock.
- **Everything else was allowed:** the timeline was short, so AI did all other work.
- **Guardrails instead of bans:** hooks, skills, lints and the harness kept the security and the regulations. They blocked PII, secrets and model calls outside the gateway.
