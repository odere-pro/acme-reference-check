---
description: "The site page of how the prototype was built: the hours, the timeline, the tools, where AI was wrong and what AI did not do."
tags: [presentation, history]
timestamp: 2026-12-10T15:00:00Z
---

# How I built it

A spec, a kit of rules and agent sessions built the prototype in 10 timed stages. Code measured each time.

## Hours

{{hours}}

- **Before the build, out of the scope:** the model choice on synthetic data, the skills and their evals. This work is in `hrm-playground` and `agentic-dev-kit`.
- **The timed build:** stages 1 to 10, the main session and the agents.
- **After the run:** checks, the real-model eval, a QA agent and the docs.

## Timeline

{{timeline}}

{{fold: Minutes for each card}}
{{cards}}
{{end}}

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

{{fold: The full AI work log}}
{{worklog}}
{{end}}

## Read more

- [The hours and how code measured them](../../docs/history/hours.md)
- [The AI work log](../../docs/history/ai-work-log.md)
- [The tools and their approval](../../docs/history/tools.md)
