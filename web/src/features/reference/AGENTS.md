---
description: "The reference feature: the tables of the API, the CLI and the make targets."
tags: [agents, presentation]
timestamp: 2026-12-15T01:47:57Z
---

# web/src/features/reference

**Bottom line:** `reference.ts` maps the OpenAPI schema, the CLI options and the make targets to table rows. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of `ui-components-kit`. The reference tables are Markdown on purpose. These tables need code cells and links to repo files, and Markdown gives both.

## How

| File | What it holds |
|---|---|
| `reference.ts` | `apiTable` and `cliTable` give the head, the alignment and the cells of each table. A cell shows as text, as code or as inline Markdown. `cliTable` joins the command and its option in one cell, so a reader can copy the full command. `apiTable` leaves out a media type that the API refuses. It also gives the OpenAPI version and the schema file for the note under the table |
| `markdown.ts` | `tableMarkdown` writes a table of `reference.ts` as a Markdown table. It escapes each text cell, and the `<` of a Markdown cell, so the Markdown renderer shows the text as it is. `fenced` writes a code block |
| `Openapi.astro` | The `{{openapi}}` widget: the table of the API paths and the link to the `openapi.json` file of the site |
| `ApiExample.astro` | The `{{api_example}}` widget: the `curl` call of `docs/usage.md` and the saved result of `site/demo/step-1.txt`, each with a Copy button |
| `ApiStatuses.astro` | The `{{api_statuses}}` widget: the status table of `docs/usage.md` |
| `Cli.astro` | The `{{cli}}` widget: the table of the CLI options. The exit codes are only in `docs/usage.md` |
| `make.ts` | `groupOf` puts each make target in one group by its name. A new target with an unknown name goes to "Other". `makeFilters` gives the filter chips, and `makeNodes` gives the table in the order of the groups |
| `Make.astro` | The `{{make}}` widget: the FilterBar with one chip for each group, and the table of the make targets. On a narrow page, `web/src/layouts/site-frame.css` hides the group column and puts the text of each target below its command |
| `make.test.ts` | The groups, the chips and the rows of the make targets |
| `Tests.astro` | The `{{tests}}` widget: the "Test it" part of `docs/usage.md` |
| `reference.test.ts` | The map of each table |
| `widgets.test.ts` | The Markdown tables, and each widget with the Astro Container API and the synthetic site data |

- **Check:** `pnpm exec vitest run src/features/reference` in `web/`.
