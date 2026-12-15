---
description: "The cards of the move of the site to Astro, with the design system package and the strict Content Security Policy (CSP)."
tags: [plan, docs, design]
timestamp: 2026-12-15T00:49:58Z
---

# Tasks: the Astro site

**Bottom line:** 29 cards move the site to Astro in 5 phases. Each card is one branch and one PR, with 300 production lines or less and one requirement ID. Since card W17, GitHub Pages deploys `web/dist`. Card W18 removed the old generator.

| id | title | files | requirement | acceptance commands | status |
|---|---|---|---|---|---|
| W1 | Astro scaffold: pinned versions, TS strict, `.nvmrc`, static config with `site` and `base`, no inline CSS, an empty Frame, `make web-setup` and `make web-build`, `web` in the structure lint | `web/`, `Makefile`, `scripts/structure_lint.py` | R-S4 | `make web-setup`; `make web-build`; `make check` | done |
| W2 | Lint and test gates: ESLint with boundaries and no-unsanitized, Stylelint, `astro check`, Vitest with coverage of 85%, `scripts/web_comments.py`, `scripts/web_trace.py`, all in `make check` and `ci.yml` | `web/`, `scripts/`, `Makefile`, `.github/workflows/ci.yml` | R-S4 | `make web-lint`; `make web-test`; `make check` | done |
| W3 | CSP: the meta policy in Frame, `theme-init.js`, `scripts/csp_check.py` with good and bad HTML fixtures, `make web-verify` | `web/`, `scripts/csp_check.py`, `Makefile` | R-S5 | `make web-build`; `make web-verify`; `make check` | done |
| W4 | Tokens: all tokens of `site/style.css` in `tokens.json` (DTCG), a build to `tokens.css` with the `--ui-` prefix, the token lint | `web/packages/ui/tokens/` | R-S6 | `make web-lint`; `make web-test`; `make check` | done |
| W5 | Theme: fonts, base, modes, type, print, code with Shiki classes | `web/packages/ui/theme/` | R-S6 | `make web-test`; `make web-verify`; `make check` | done |
| W5b | Mode: `mode.ts` and ModeSwitch, split from W5 to stay under 300 lines | `web/packages/ui/behaviours/`, `web/packages/ui/components/ModeSwitch/` | R-S6 | `make web-test`; `make web-verify`; `make check` | done |
| W6 | Primitives, part 1: Badge, Link, Kicker, Lead, VisuallyHidden, each with fixtures and a Container API test | `web/packages/ui/components/` | R-S6 | `make web-test`; `make check` | done |
| W6b | Primitives, part 2: Table, Figure, Button, ProgressBar, each with fixtures and a Container API test | `web/packages/ui/components/` | R-S6 | `make web-test`; `make check` | done |
| W7 | Chart patterns: StatTiles, BarChart, BulletChart, Legend, with the maths of `scripts/site_charts.py` in pure TS and the same cases as its tests | `web/packages/ui/components/` | R-S6 | `make web-test`; `make check` | done |
| W7b | Chart patterns, part 2: the second half of the W7 components, split by path to stay under 300 lines | `web/packages/ui/components/` | R-S6 | `make web-test`; `make check` | done |
| W8 | DataTable, FilterBar, CopyButton, `csv-table.ts`, `filters.ts` with DOM APIs only | `web/packages/ui/` | R-S6 | `make web-test`; `make check` | done |
| W8b | Table behaviours, part 2: the second half of the W8 components and behaviours, split by path | `web/packages/ui/` | R-S6 | `make web-test`; `make check` | done |
| W9 | Layouts: Frame, Part, Section, DocLayout, Toc, PartNav, `scrollspy.ts`, `progress.ts` | `web/packages/ui/layouts/`, `web/packages/ui/behaviours/` | R-S6 | `make web-test`; `make web-verify`; `make check` | done |
| W9b | Layouts, part 2: the second half of the W9 layouts and behaviours, split by path | `web/packages/ui/layouts/`, `web/packages/ui/behaviours/` | R-S6 | `make web-test`; `make web-verify`; `make check` | done |
| W10 | The `/design` catalogue from the fixtures, the procedure to apply a new design, the extraction check with `npm pack` | `web/src/catalogue/`, `web/src/pages/design.astro`, `web/packages/ui/AGENTS.md` | R-S6 | `make web-pack-check`; `make web-verify`; `make check` | done |
| W11 | `scripts/site_export.py`: JSON and CSV from the functions of `site_data.py` and `site_widgets.py` | `scripts/site_export.py` | R-S4 | `make web-build`; `make check` | done |
| W11b | The Zod schemas of the site data and a loader that stops the build on bad data | `web/src/data/` | R-S4 | `make web-build`; `make check` | done |
| W12 | Move `site/pages/*.md` to `web/src/content/parts/`, the segment renderer and the widget registry | `web/src/content/`, `web/src/lib/`, `web/src/features/presentation/` | R-S4 | `make web-test`; `make check` | done |
| W12b | The repo links rehype plugin, a port of `link()`, `code_link()` and `repo_path()` with the cases of `scripts/tests/test_build_site.py` | `web/src/lib/` | R-S4 | `make web-test`; `make check` | done |
| W13 | Features: overview tiles, try (models, pulls), architecture (diagrams, latency, NFR) | `web/src/features/` | R-S4 | `make web-build`; `make web-verify`; `make check` | done |
| W14 | Features: practices and data (signals, evals, review with masked notes), reference (API, OpenAPI, CLI, make, tests), backlog, FAQ | `web/src/features/` | R-S4 | `make web-build`; `make web-verify`; `make check` | done |
| W15 | Docs pages: the collections of `docs/` and `docs/adr/`, the frontmatter schema, `/docs/[...slug]`, the navigation | `web/src/content.config.ts`, `web/src/pages/docs/`, `web/src/features/docs-pages/` | R-S4 | `make web-build`; `make web-verify`; `make check` | done |
| W15b | Widget components, part 1: the components of the overview, try and architecture widgets in `widgetComponents`, each from the export | `web/src/features/` | R-S4 | `make web-test`; `make web-build`; `make check` | open |
| W15c | Widget components, part 2: the components of the practices, data, reference, backlog and FAQ widgets in `widgetComponents` | `web/src/features/` | R-S4 | `make web-test`; `make web-build`; `make check` | open |
| W15d | The home page: the 9 parts in `index.astro` with Frame, Part, Section, PartNav, Toc and ModeSwitch | `web/src/pages/index.astro`, `web/src/features/presentation/` | R-S4 | `make web-build`; `make web-verify`; `make web-e2e`; `make check` | open |
| W16 | Playwright with axe and the CSP violation check, the `web-e2e` CI job, the JS budget of 30 KB gzip | `web/e2e/`, `web/playwright.config.ts`, `.github/workflows/ci.yml`, `Makefile` | R-S6 | `make web-e2e`; `make check` | done |
| W17a | The gaps of the home page before the switch: the masked FHIR bundle in each case note, the heading ids `models-that-do-not-pass` and `why-each-pattern`, and a check of the PII-shaped strings in `web/dist` | `scripts/site_widgets.py`, `scripts/dist_pii.py`, `web/src/data/`, `web/src/features/data-review/`, `web/src/features/try/`, `web/src/features/architecture/` | R-S4 | `make web-build`; `make web-verify`; `make check` | done |
| W17 | Parity: each heading, table row and number of the old page is on the new home page. The first screen differs by 1% or less at 1280, 1600 and 1920 px in both modes. The gaps of W17a stay fixed: each case note has its masked FHIR bundle, the heading ids `models-that-do-not-pass` and `why-each-pattern` exist, and the mode switch is in a 900 px viewport. Then `pages.yml` and `site_bundle.py` use `web/dist` | `web/parity/`, `web/playwright.parity.config.ts`, `.github/workflows/pages.yml`, `scripts/site_bundle.py` | R-S4 | `make web-build`; `make web-verify`; `make web-parity`; `make check` | done |
| W18 | Remove the old generator: `build_site.py`, `site_frame.py`, `site_code.py`, `site_charts.py`, the HTML parts of `site_widgets.py`, `site/style.css`, `site/site.js`. Also remove `web/parity/`, `make web-parity`, its CI step and `make site`, because they need the old generator. Update the docs and the AGENTS files | `scripts/`, `site/`, `docs/`, `web/parity/`, `Makefile`, `.github/workflows/ci.yml` | R-S4 | `make web-build`; `make web-verify`; `make check` | done |

## Order

- **Phase 1:** W1, W2, W3, in this order.
- **Phase 2 and phase 3 in parallel:** W4 to W10 (the design system), and W11 to W15 (the data and the content).
- **Phase 4:** W16, then W15b, W15c and W15d, then W17a, W17 and W18, in this order. W15b to W15d build the home page, which no earlier card built.

The design of each card is in architecture decision record (ADR) [0025](../../adr/0025-astro-site-and-design-system.md).
