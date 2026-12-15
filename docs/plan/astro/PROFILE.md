---
description: "The team profile of the move of the site to Astro: the audience, the lanes, the gates, the red lines and the cut order."
tags: [plan, docs, design]
timestamp: 2026-12-15T00:49:58Z
---

# Team profile: the Astro site

**Bottom line:** each role agent reads this file first. It takes each project fact from this file, from architecture decision record (ADR) 0013 and from `docs/plan/astro/TASKS.md`.

## Audience

- Users: the interview panel reads the site. Future designers and other projects reuse `@refgap/ui`.
- Judges: the owner approves the plan and each merge.

## Lanes

| Lane | Builder agent | Gate command |
|---|---|---|
| code | developer | `make check` |
| docs | document-author | `make lint-style` |
| qa | qa | `make check` |

## Gates

| Gate | Command | Proof |
|---|---|---|
| repo gate | `make check` | exit code 0 |
| site build | `make web-build` | exit code 0, from card W1 |
| CSP and build check | `make web-verify` | exit code 0, from card W3 |
| browser tests | `make web-e2e` | exit code 0, from card W16 |

## Red lines

| Line | Rule | Proof command |
|---|---|---|
| RL-1 | A built page loads no file from another host and has no inline code | `make web-verify` |
| RL-2 | The build holds no PII-shaped string | `make pii-scan` |
| RL-3 | A component uses no colour or size outside the tokens | `make web-lint` |
| RL-4 | `@refgap/ui` imports nothing from `web/src/` and holds no project fact | `make web-lint` |
| RL-5 | The code has no comments | `make lint-code` |
| RL-6 | A page holds no number of its own. Each number comes from the export | `make check` |

## Cut order

1. Trusted Types in the Content Security Policy (CSP).
2. The interactive states of the `/design` page.
3. The ADR pages.
4. The JavaScript (JS) budget.

## Never-cut line

The strict CSP, the same look as the current site, and a design system package with no project facts.

## Product sources

spec/02-compiled-spec.md
docs/adr/0013-astro-site-and-design-system.md
site/AGENTS.md

## Design sources

AGENTS.md
CONTRIBUTING.md
docs/adr/0013-astro-site-and-design-system.md
docs/adr/0003-feature-packages.md
site/style.css
site/site.js
scripts/build_site.py

## Context

- Pack budget: 600 lines.
- Pack command: `python3 -m devkit_context for <paths of the task> --req <ID>`
- Context command: `python3 -m devkit_context`

## Frozen files

src/**
data/**
eval/**
.env
