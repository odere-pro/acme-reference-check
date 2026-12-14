---
description: "The components of the package: one folder for each component, with its types, fixtures, test and props table."
tags: [agents, design]
timestamp: 2026-12-15T01:06:10Z
---

# components

**Bottom line:** each component has one folder with 5 files: `X.astro`, `X.types.ts`, `X.fixtures.ts`, `X.test.ts` and `AGENTS.md`. Each file has 150 lines or less.

## Why

A component gets all its text and numbers through props and slots. Thus it holds no project fact, and the `/design` page can show each one from its fixtures.

## How

| Component | What it shows |
|---|---|
| [Badge](Badge/AGENTS.md) | A short state label in the colour of its tone |
| [BarChart](BarChart/AGENTS.md) | Step budgets against a target, with a measured bar |
| [BulletChart](BulletChart/AGENTS.md) | One bullet bar for each signal |
| [Button](Button/AGENTS.md) | A button with a plain look or a chip look |
| [CopyButton](CopyButton/AGENTS.md) | A copy button over a code block |
| [DataTable](DataTable/AGENTS.md) | A table from comma separated values |
| [Figure](Figure/AGENTS.md) | An image or a drawing with a caption |
| [FilterBar](FilterBar/AGENTS.md) | Chips that filter the rows of a table |
| [Kicker](Kicker/AGENTS.md) | A short label above a heading |
| [Lead](Lead/AGENTS.md) | The opening sentence of a part |
| [Legend](Legend/AGENTS.md) | The keys of a chart |
| [Link](Link/AGENTS.md) | A link with a default look or a quiet look |
| [ModeSwitch](ModeSwitch/AGENTS.md) | The button that switches between the dark mode and the light mode |
| [PartNav](PartNav/AGENTS.md) | The links to the parts, with a counter |
| [ProgressBar](ProgressBar/AGENTS.md) | A native progress bar with the dotted look |
| [StatTiles](StatTiles/AGENTS.md) | Large value tiles |
| [Table](Table/AGENTS.md) | A data table with a caption and number columns |
| [Toc](Toc/AGENTS.md) | The links to the sections of one part |
| [VisuallyHidden](VisuallyHidden/AGENTS.md) | Text for a screen reader only |

## Rules

- **Types:** `X.types.ts` exports `Props`.
- **Fixtures:** `X.fixtures.ts` exports `fixtures`, a record of named props.
- **Styles:** scoped styles only, with the `--ui-` variables only. No `style` attribute and no inline handler.
- **Tests:** `X.test.ts` renders the component with the Astro Container API.
