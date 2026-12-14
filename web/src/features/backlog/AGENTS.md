---
description: "The backlog feature: the open items of each TODO.md file."
tags: [agents, presentation]
timestamp: 2026-12-15T01:47:57Z
---

# web/src/features/backlog

**Bottom line:** `backlog.ts` maps the TODO groups of the export to the items of the next steps page. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of the design system package.

## How

| File | What it holds |
|---|---|
| `backlog.ts` | `backlog` gives each group with the label, the TODO file, the link base and the Markdown of each item. `openCount` counts the items |
| `nodes.ts` | `todoNodes`: a heading for each group, then a list of the items. Each item links its TODO file on GitHub. The page splits the part at these headings |
| `Todos.astro` | The `{{todos}}` widget: renders `todoNodes` |
| `widget.test.ts` | The backlog widget with the Astro Container API and the synthetic site data |
| `backlog.test.ts` | The map of the groups and the count |

- **Check:** `pnpm exec vitest run src/features/backlog` in `web/`.
