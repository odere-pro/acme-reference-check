---
description: "The team profile of the design system workbench: the audience, the lanes, the gates, the red lines and the cut order."
tags: [plan, docs, design]
timestamp: 2026-12-15T09:48:04Z
---

# Team profile: the design system workbench

**Bottom line:** each role agent reads this file first. It takes each project fact from this file, from architecture decision record (ADR) 0026 and from `docs/plan/workbench/TASKS.md`.

## Audience

- Users: the designers and the agents that change the look of the site.
- Other users: the projects that reuse `odere_ds`, and the readers of the design pages on GitHub Pages.
- Judges: the owner approves the plan and each merge.

## Priorities

Quality first, then few bugs, then a steady delivery. Speed is not a priority. A slow card is acceptable. A large card is not.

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
| CSP and build check | `make web-verify` | exit code 0 |
| browser tests | `make web-e2e` | exit code 0 |
| extraction check | `make web-pack-check` | exit code 0 |
| CI | `gh pr checks <n>` | all checks pass, quoted in the card report |

## Red lines

| Line | Rule | Proof command |
|---|---|---|
| RL-1 | A built page loads no file from another host and has no inline code | `make web-verify` |
| RL-2 | The build holds no PII-shaped string | `make pii-scan` |
| RL-3 | A component uses no colour or size outside the tokens | `make web-lint` |
| RL-4 | `odere_ds` imports nothing from `web/src/` and holds no project fact | `make web-lint` |
| RL-5 | The code has no comments | `make lint-code` |
| RL-6 | The workbench holds no copy of a token, a fixture or a prop | `make web-test` |
| RL-7 | `ds serve` writes only `tokens/tokens.json`, and only after the checks pass | `make web-test` |
| RL-8 | Each page under `/design/` passes axe and has no CSP violation in both modes | `make web-e2e` |
| RL-9 | The CSP of ADR 0025 does not change | `make web-verify` |

## Cut order

1. The print page of the foundations.
2. The use-on-site scan of the component pages.
3. `ds diff`.
4. The hover and focus screenshots.

## Never-cut line

The strict Content Security Policy (CSP), one build for the work loop and the site, and the fixtures as the single source. Also the browser gate of red line 8.

## Product sources

docs/adr/0026-design-system-workbench.md
docs/adr/0025-astro-site-and-design-system.md
web/packages/ui/AGENTS.md

## Design sources

AGENTS.md
CONTRIBUTING.md
docs/adr/0026-design-system-workbench.md
docs/adr/0025-astro-site-and-design-system.md
web/packages/ui/AGENTS.md
web/packages/ui/components/AGENTS.md
web/packages/ui/behaviours/AGENTS.md
web/packages/ui/tokens/AGENTS.md
web/packages/ui/workbench/AGENTS.md
web/packages/ui/cli/AGENTS.md

## Context

- Pack budget: 600 lines.
- Pack command: `python3 -m devkit_context for <paths of the task> --req <ID>`
- Context command: `python3 -m devkit_context`

## Frozen files

src/**
data/**
eval/**
.env
web/src/**/csp.ts
