---
description: "The try feature: the models that you can use and the pull commands of the local models."
tags: [agents, presentation]
timestamp: 2026-12-15T01:38:54Z
---

# web/src/features/try

**Bottom line:** `models.ts` splits the models that pass from the others, and `pulls.ts` writes the pull commands. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of the design system package.

## How

| File | What it holds |
|---|---|
| `models.ts` | The columns of the 2 model tables, `modelLists` and the badge of each result |
| `pulls.ts` | `pullCommands`: one `ollama pull` line for each local model of `models.yaml` |
| `Models.astro` | The `{{models}}` widget: the table of the models that pass, the retention note, the table of the other models with a Badge for each result, and the CSV link |
| `Pulls.astro` | The `{{pulls}}` widget: the pull commands in 2 code blocks, each with a CopyButton |
| `widgets.test.ts` | Renders the 2 widgets with the Astro Container API and the synthetic site data |
| `models.test.ts` | The order of the results, the badges, the columns and the pull commands |

- **Model table style:** `.models` sets `display: table`. Its scoped selector is more specific than `.prose :global(table)` of `presentation/Prose.astro`, so the model tables fill the width.
- **Check:** `pnpm exec vitest run src/features/try` in `web/`.
