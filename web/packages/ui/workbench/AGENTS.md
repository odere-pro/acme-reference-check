---
description: "The design system workbench of odere_ds: the registry of the components and the layouts, and the workbench.json data."
tags: [agents, design]
timestamp: 2026-12-15T13:55:40Z
---

# workbench

**Bottom line:** the registry finds the files of each component and each layout with `import.meta.glob`. The workbench holds no copy of a token, a fixture or a prop. `workbench.json` lists the components, the fixtures and the pages.

## Why

Architecture decision record (ADR) [0026](../../../../docs/adr/0026-design-system-workbench.md) builds the workbench from the package files only. Then a new component or a new fixture shows on the design pages with no change in the workbench.

## How

| File | What it holds |
|---|---|
| `registry.ts` | `registry`: one entry for each folder under `components/` and `layouts/`, with its `.astro` component, its fixtures, the text of its `X.types.ts` and the text of its `AGENTS.md`. `gaps` lists the folders that miss `Props`, a `default` fixture or a `long` fixture. `workbench` gives the data of `workbench.json` |
| `endpoint.ts` | `GET`: the `workbench.json` file. Until card W20, `index.ts` exports it as `workbenchFile` and `web/src/pages/design/workbench.json.ts` adds it to the site. W20 adds it with `injectRoute` and removes the export |

- **Pages:** each path in `workbench.json` is relative to the base path of the workbench. `""` is the index, `components/<name>/` is a component page, and `components/<name>/<fixture>/` is the isolated page of a fixture. A layout uses `layouts/`. The name is in kebab case, for example `components/data-table/`.
- **Component file:** only `X/X.astro` is the component of the folder `X`. Another `.astro` file in the folder is a part of it.
- **Completeness:** the registry test fails when `gaps(registry)` is not empty. Each new folder needs a `Props` type, a `default` fixture and a `long` fixture. The `long` fixture has long text and many items, so the page shows the overflow and the wrap.
- **Tests:** each test title starts with `R-S6`.
