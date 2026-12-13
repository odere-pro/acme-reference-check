---
description: "The site page of how the prototype was built: the tools, where AI was wrong and what AI did not do."
tags: [presentation]
timestamp: 2026-12-10T15:00:00Z
---

# How I built it

A spec, a kit of rules and agent sessions built the prototype in 10 stages. Each stage had cards, and each card was one PR.

## Tools

- **Claude Code:** read the prompt of each stage, wrote the tests first, then the code, and merged after a green CI.
- **Sub-agents:** did research, checks and QA in parallel.
- **The local model:** found text and gave quotes. Code checked each quote.
- **Kit hooks and lints:** stopped PII, secrets and calls outside the gateway, and checked STE.
- **mypy, ruff, pytest, gh and gitleaks:** types, lints, tests, PRs and the secret scan.

## Where AI was wrong

- **It skipped the hard parts:** the first code had no observability, no logs and little error handling. Later cards added the audit line, the alerts and the error codes.
- **It made up facts:** it wrote PR counts that no command measured. A review against `gh` caught it.
- **It drifted from the prompt:** in long sessions it left the prompt of the stage and did other work. The stage cards and the review brought it back.
- **It fixed too little:** it fixed the injection for one wording only. A test with other wordings caught it.
- **It broke a rule:** it put a phone-shaped string in test code. The privacy hook blocked it.

## What I did not let AI do

- **Own a decision:** the thresholds, the labels, the intended purpose and the release stay with the owner.
- **Guardrails instead of bans:** hooks, skills, lints and the harness kept the security and the regulations. They blocked PII, secrets and model calls outside the gateway.
