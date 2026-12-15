---
description: "The reference feature: the tables of the API, the CLI and the make targets."
tags: [agents, presentation]
timestamp: 2026-12-15T01:47:57Z
---

# web/src/features/reference

**Bottom line:** `reference.ts` maps the OpenAPI schema, the CLI options, the exit codes and the make targets to table rows. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of the design system package. The reference tables are Markdown on purpose. The Table component of `odere_ds` takes text cells only. These tables need code cells and links to repo files.

## How

| File | What it holds |
|---|---|
| `reference.ts` | `apiTable`, `cliTable`, `exitTable`, `variableTable` and `makeTable` give the head, the alignment and the cells of each table. A cell shows as text, as code or as inline Markdown. `apiTable` also gives the OpenAPI version and the schema file for the note under the table |
| `markdown.ts` | `tableMarkdown` writes a table of `reference.ts` as a Markdown table. It escapes each text cell, and the `<` of a Markdown cell, so the Markdown renderer shows the text as it is |
| `Openapi.astro` | The `{{openapi}}` widget: the table of the API paths and the link to the `openapi.json` file of the site |
| `Cli.astro` | The `{{cli}}` widget: the table of the CLI options, the table of the exit codes and the table of the environment variables |
| `Make.astro` | The `{{make}}` widget: the table of the make targets |
| `Usage.astro`, `Tests.astro`, `Api.astro` | The `{{tests}}` and `{{api}}` widgets: the Markdown of the 2 parts of `docs/usage.md` |
| `reference.test.ts` | The map of each table |
| `widgets.test.ts` | The Markdown tables, and each widget with the Astro Container API and the synthetic site data |

- **Check:** `pnpm exec vitest run src/features/reference` in `web/`.
