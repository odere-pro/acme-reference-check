---
description: "The design system package @refgap/ui: the tokens, the theme, the components, the layouts and the behaviours."
tags: [agents, design]
timestamp: 2026-12-15T00:55:08Z
---

# @refgap/ui

**Bottom line:** this package holds the design system of the site. It imports nothing from `web/src/` and holds no project fact. Its public API is `index.ts`.

## Why

Architecture decision record (ADR) [0013](../../../docs/adr/0013-astro-site-and-design-system.md) keeps the design system apart from the site. Then other projects can use it, and the package can move to its own repo with no code change.

## How

| File | What it holds |
|---|---|
| `package.json` | The name `@refgap/ui` and the export of `index.ts` |
| `index.ts` | The public API. It is empty until card W4 |

- **Rules:** no project word, number or repo path. No import from `web/src/`. The code has no comments.
