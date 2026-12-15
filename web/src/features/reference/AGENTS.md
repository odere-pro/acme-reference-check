---
description: "The reference feature: the tables of the API, the CLI and the make targets."
tags: [agents, presentation]
timestamp: 2026-12-15T01:47:57Z
---

# web/src/features/reference

**Bottom line:** `reference.ts` maps the OpenAPI schema, the CLI options, the exit codes and the make targets to table rows. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0013](../../../../docs/adr/0013-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of the design system package.

## How

| File | What it holds |
|---|---|
| `reference.ts` | `apiTable`, `cliTable`, `exitTable` and `makeTable` give the head and the cells of each table. A cell tells if it shows as code |
| `reference.test.ts` | The map of each table |

- **Check:** `npx vitest run src/features/reference` in `web/`.
