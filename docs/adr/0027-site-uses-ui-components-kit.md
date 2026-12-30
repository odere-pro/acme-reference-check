---
description: "Take the look of the site from the public npm package ui-components-kit and remove the design system package from this repo."
tags: [adr, docs, design]
timestamp: 2026-12-26T10:16:59Z
---

# ADR 0027: the site uses ui-components-kit

**Bottom line:** the site will take its tokens, its fonts and its components from the public npm package `ui-components-kit`. This repo will hold the case study, its site and its delivery tools only. The diagrams stay in this repo as scalable vector graphics (SVG) figures.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-26 |
| Requirement | R-S4, R-S5, R-S6 |
| Source | `web/package.json`, `web/src/`, `docs/adr/0025-astro-site-and-design-system.md` |

## Context

Architecture decision record (ADR) 0025 made the design system package `odere_ds` in a folder of `web/`. This decision removed that folder. ADR 0026 added a workbench, a theme panel and the `ds` command. The design system now has its own repo and its own releases on npm. Two copies of one design system can drift. The copy in this repo also hides the case study from a reader.

## Options

1. **Keep `odere_ds` in this repo.** Nothing changes, but each correction of a component is necessary two times.
2. **Use the npm package and draw the diagrams with it.** The package has no component that changes the colours of a diagram with the mode.
3. **Use the npm package and keep the diagrams in this repo.** The site keeps one colour file for the diagrams.

## Decision

Option 3. The site will obey these rules:

- **Package:** `web/package.json` names an exact version of each `@odere-pro/ui-components-kit-*` package that the site imports.
- **Look:** a style of the site uses the tokens of the package. `web/src/layouts/site-frame.css` holds the few layout rules that the site adds to the Frame.
- **Side columns:** the Frame of the package has the side controls (`sideControls`). A reader can change the width of each column and collapse it. Until version 1.0.0 of the package, the site had its own code for this. The site keeps its own look for these buttons, as styles in `site-frame.css`. `web/public/theme-init.js` moves a width and a collapsed state that the old site saved, one time. The new storage keys are `odere-pro-<side>-width` and `odere-pro-<side>-collapsed`.
- **Diagrams:** `web/src/features/architecture/Diagram.astro` draws each SVG file inline. `diagram-colours.css` holds the colours of the diagrams for the dark mode, the light mode and print. They are the colours of the old site.
- **Mode:** the attribute on `html` is `data-mode` and the storage key is `odere-pro-mode`. `web/public/theme-init.js` moves a mode that the old site saved, one time. `web/src/layouts/ModeButton.astro` gives the mode button a sun and a moon.
- **Content Security Policy (CSP):** the policy of ADR 0025 does not change.

## Consequences

- The `/design/` pages, the theme panel, the `ds` command and the `ui-change` skill go away. An old link to `/design/` gives a 404 page.
- The key `T` changes the mode only while the mode button has the focus. This is the rule of the package.
- The site has the fonts and the colours of the package. In the light mode, a diagram shows as a white panel on a grey page.
- pnpm waits for 24 hours before it installs a new version of a package. The packages `@odere-pro/ui-components-kit-*` are the one exception, because the owner of this repo publishes them. A bad release of these packages thus reaches the site with no wait.
- A change to a component goes to the repo of the package first, then to this repo as a new version.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| Each token of a site style is a token of the package | `web/src/lib/kit-tokens.test.ts` in `make web-test` | A style uses a `--ui-` name that the package does not have |
| A site style has no colour and no size of its own | Stylelint in `make web-lint` | A style outside the exceptions of `web/src/TODO.md` has a hex colour, a colour function or a length unit |
| Each page has the strict CSP | `scripts/csp_check.py` in `make web-verify` | A page has a different CSP meta tag or inline code |
| Each page obeys WCAG 2.2 AA | `web/e2e/a11y.test.ts` in `make web-e2e` | axe finds a serious or critical issue |
| The behaviour stays | `web/e2e/behaviour.test.ts` in `make web-e2e` | The mode, a filter, a case row, Copy, the part counter, a side column or a download does not work |
