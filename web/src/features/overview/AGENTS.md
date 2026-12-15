---
description: "The overview feature: the tiles of the key eval results on the first part of the site."
tags: [agents, presentation]
timestamp: 2026-12-15T01:38:54Z
---

# web/src/features/overview

**Bottom line:** `tiles.ts` maps the key eval rows to the tiles of part 1. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of the design system package.

## How

| File | What it holds |
|---|---|
| `tiles.ts` | `tiles` gives one tile for each key metric: the label, the value, the detail and the note. The number of runs comes from the all-runs row of the eval data |
| `Tiles.astro` | The `{{tiles}}` widget: the StatTiles component with the tiles of `tiles.ts`, and the CSV link |
| `widget.test.ts` | Renders the widget with the Astro Container API and the synthetic site data |
| `tiles.test.ts` | The order, the words and the percent of each tile |

- **Check:** `pnpm exec vitest run src/features/overview` in `web/`.
