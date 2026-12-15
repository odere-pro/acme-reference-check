---
description: "The Astro site: the pages, the layouts and the design system package of the presentation site."
tags: [agents, design]
timestamp: 2026-12-15T00:55:08Z
---

# web

**Bottom line:** `web/` holds the static Astro build of the presentation site. `packages/ui` holds the design system package `@refgap/ui`. The old site in `site/` deploys until card W17 passes.

## Why

Architecture decision record (ADR) [0013](../docs/adr/0013-astro-site-and-design-system.md) moves the site to Astro. A static build gives pages with no inline code, so a strict Content Security Policy (CSP) can apply. A separate package lets other projects use the components.

## How

| File | What it holds |
|---|---|
| `.nvmrc` | The Node.js version: 22, the long-term support (LTS) line |
| `package.json`, `package-lock.json` | The exact versions of the tools and the npm workspaces |
| `astro.config.mjs` | Static output, the `site` and `base` of the GitHub Pages URL, and no inline style sheets |
| `tsconfig.json` | TypeScript in the strictest mode of Astro |
| `src/layouts/Frame.astro` | The frame of each page: the `head` and the `body` |
| `src/pages/index.astro` | The one page of the presentation |
| `packages/ui/` | The design system package `@refgap/ui`. Its public API is `index.ts` |

- **Install:** `make web-setup` runs `npm ci`. Use the Node.js version of `.nvmrc`.
- **Build:** `make web-build` writes the site into `dist/`. `dist/`, `node_modules/` and `.astro/` are not in Git.
- **Versions:** each version in `package.json` is exact. Change a version only with its lock file.
- **Rules:** the code has no comments. `packages/ui` imports nothing from `src/`. A page holds no number of its own.
