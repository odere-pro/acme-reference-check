---
description: "The practices feature: the signals of the team practices as a bullet chart."
tags: [agents, presentation]
timestamp: 2026-12-15T01:43:51Z
---

# web/src/features/practices

**Bottom line:** `signals.ts` maps the signal rows to the numbers of the bullet chart. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of the design system package.

## How

| File | What it holds |
|---|---|
| `signals.ts` | `signals` gives the label, the baseline value, the target and the unit of each signal, and the legend words |
| `Signals.astro` | The `{{signals}}` widget: the BulletChart of the signals and the CSV link |
| `widget.test.ts` | The signals widget with the Astro Container API and the synthetic site data |
| `signals.test.ts` | The map of one signal row |

- **Check:** `pnpm exec vitest run src/features/practices` in `web/`.
