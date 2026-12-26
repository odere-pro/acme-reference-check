---
description: "Build the site with Astro, a design system package that can move to its own repo, and a strict Content Security Policy (CSP) tag."
tags: [adr, docs, design]
timestamp: 2026-12-15T00:49:58Z
---

# ADR 0025: an Astro site, a design system package and a strict CSP

**Bottom line:** the presentation site will move from the Python generator to a static Astro build in `web/`. The design system will be the package `odere_ds` in `web/packages/ui`, with the current look and no project facts. Each page will have a strict Content Security Policy (CSP) meta tag with Trusted Types.

| Field | Value |
|---|---|
| Status | Accepted. [ADR 0027](0027-site-uses-ui-components-kit.md) replaces the design system package |
| Date | 2026-12-15 |
| Requirement | R-S4, R-S5, R-S6 |
| Source | `web/`, `scripts/site_export.py`, `.github/workflows/pages.yml` |

## Context

`make site` builds one HTML page from Python string templates. The theme is one CSS file and the behaviour is one script file. Other projects cannot use the components, and a designer cannot apply a new design without a code change. The files of `docs/` are not on the site. The page has one inline script and no CSP. GitHub Pages serves static files only and cannot set HTTP headers.

## Options

1. **Keep the Python generator.** Add a meta CSP and move the inline script to a file. This is small, but it does not give reusable components or docs pages.
2. **Astro with a UI framework (React or Svelte islands).** The islands need a hydration runtime and an inline loader script, so `script-src 'self'` does not hold.
3. **Astro with plain TypeScript and a separate design system package.** The pages are static HTML and the scripts are bundled files.

## Decision

Option 3. The site will obey these rules:

- **Package:** `web/packages/ui` (`odere_ds`) holds the tokens, the theme, the components, the layouts and the behaviours. It imports nothing from `web/src/`. It holds no project word, number or repo path. Its public API is `index.ts`.
- **Same look:** the package ports the current tokens, the 3-column frame and the behaviour of `site/style.css` and `site/site.js`. This is a port, not a redesign.
- **Tokens:** one W3C Design Tokens Community Group (DTCG) file, `tokens.json`, is the source. A build step writes `tokens.css` with the `--ui-` prefix. A component uses only these variables.
- **Components:** one folder for each component, with the component, its types, its fixtures, its test and its `AGENTS.md`. The logic is in headless `behaviours/*.ts` modules. A component gets its data through props and slots only.
- **No UI framework:** the interactive code is plain TypeScript in Astro `<script>` modules. Astro bundles each one into an external file.
- **Data:** Python keeps the data. `scripts/site_export.py` writes JSON and CSV into `web/src/data/`. Zod schemas check each file at build time.
- **Content:** the part pages stay Markdown with `{{name: arg}}` lines, so `lint-style` checks them. The docs pages read `docs/**/*.md` directly.
- **CSP:** each page has this meta tag: `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'; require-trusted-types-for 'script'`. The build writes no inline script, no inline style and no `style` attribute.

## Consequences

- The repo gets a second toolchain: Node.js, pinned in `web/.nvmrc`, with `web/package-lock.json`. CI installs it with `npm ci`.
- A meta tag cannot hold `frame-ancestors` or `report-uri`. Another site can show the pages in a frame, and the browser sends no violation reports.
- The old generator stays and deploys until the parity card passes. Then the old HTML code goes away. The data functions of `site_data.py` and `site_widgets.py` stay.
- To move the package to its own repo, move the folder and publish it. No code change is necessary.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The package imports nothing from the app | ESLint boundaries in `make web-lint`, the `npm pack` build check | `packages/ui` imports a path of `web/src/`, or a fixture app cannot build from the packed file |
| A component uses only tokens | Stylelint in `make web-lint` | A colour or a size is not a `--ui-` variable outside `tokens.css` |
| Each page has the strict CSP and no inline code | `scripts/csp_check.py` in `make web-verify` | A built page has no exact CSP meta tag, or it has an inline script, an inline style, a `style` attribute, an `on*` handler or a file from another host |
| No comments in the web code | `scripts/web_comments.py` in `make lint-code` | A `.ts`, `.astro`, `.css` or `.mjs` file has a comment |
| The site has the same look | The parity card W17 | A screenshot of the new page differs by more than 1% from the old page |

**Reviewer checks:** a page holds no number of its own. The reviewer compares each number with the export.
