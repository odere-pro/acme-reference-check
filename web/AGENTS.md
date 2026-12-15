---
description: "The Astro site: the pages, the layouts and the design system package of the presentation site."
tags: [agents, design]
timestamp: 2026-12-15T00:55:08Z
---

# web

**Bottom line:** `web/` holds the static Astro build of the presentation site. `packages/ui` holds the design system package `odere_ds`. GitHub Pages deploys `web/dist`.

## Why

Architecture decision record (ADR) [0025](../docs/adr/0025-astro-site-and-design-system.md) moves the site to Astro. A static build gives pages with no inline code, so a strict Content Security Policy (CSP) can apply. A separate package lets other projects use the components.

## How

| File | What it holds |
|---|---|
| `.nvmrc` | The Node.js version: 26, the active long-term support (LTS) line |
| `package.json`, `pnpm-lock.yaml` | The exact versions of the tools, and the pnpm version in `packageManager` |
| `pnpm-workspace.yaml` | The workspace `packages/ui` and the install rules of pnpm: exact versions on add, a stop on a wrong Node.js version or a missing peer dependency, and no build script of a dependency. `allowBuilds` is the allow list of build scripts. It is empty, because no dependency needs its build script |
| `.npmrc` | The registry. pnpm reads only the registry and the login keys from this file, so the install rules are in `pnpm-workspace.yaml` |
| `tsconfig.json` | TypeScript in the strictest mode of Astro |
| `eslint.config.mjs` | ESLint: the Astro rules, the strict TypeScript rules, the boundary of `packages/ui`, no unsafe HTML, no `innerHTML` and no `set:html` |
| `.stylelintrc.json`, `.stylelintignore`, `.prettierrc.json`, `.prettierignore` | Stylelint with the standard rules, and Prettier with the Astro plugin. An `overrides` entry applies RL-3 to the style blocks of `src/`: no colour value and no length unit of its own. `src/lib/stylelint.test.ts` tests it, and `src/TODO.md` lists each exception. The ignore files skip the build output and the generated data, so a second `make check` in one checkout does not fail |
| `src/lib/url.ts` | `withBase`: joins the base path of the site and a page path |
| `src/layouts/Frame.astro` | The frame of each page: the `head` with the Content Security Policy (CSP) meta tag as the first element after the charset, and the `body` |
| `src/lib/csp.ts` | The CSP of architecture decision record (ADR) 0025 |
| `public/theme-init.js` | Sets the saved mode before the first paint. An external file, because the CSP allows no inline script |
| `public/favicon.svg`, `public/favicon.ico` | The icon of the site. `layouts/Frame.astro` links both |
| `src/pages/index.astro` | The one page of the presentation: the Frame of `odere_ds` with the PartNav, the ProgressBar, the author links and the ModeSwitch on the left, each part of `features/presentation/home.ts` in the main column, and one Toc for each part on the right. The title stays "Referral completeness check", because `e2e/home.test.ts` checks it. `features/presentation/page.test.ts` tests the page |
| `src/pages/openapi.json.ts` | The OpenAPI schema of the code as a file of the site. The `{{openapi}}` widget links it |
| `src/pages/diagrams/[name].svg.ts` | Each SVG of `docs/diagrams/` as a file of the site: the source files that links open. The pages draw each diagram inline with the `{{diagram}}` widget. `features/presentation/diagrams.test.ts` tests it |
| `src/pages/data/[name].csv.ts` | One download file for each CSV file of the site data. A widget links it with `features/presentation/Source.astro` |
| `src/content.config.ts`, `src/pages/docs/[...slug].astro` | The collections of `docs/` and `docs/adr/`, and one page for each doc. See `src/features/docs-pages/AGENTS.md` |
| `src/data/` | `schema.ts` and `load.ts`: the Zod schemas of the site data. `index.ts` loads the data, and `pages/index.astro` imports it, so a missing file, an extra file or bad data stops the build. Each page that uses the site data imports it from `src/data`. Do not remove the import in `pages/index.astro`: it is the build gate. `scripts/site_export.py` writes the JSON and CSV files here. They are not in Git. `csv.ts` gives the text of each CSV file. `tests/fixtures/` holds a synthetic test personal identity number, which the schema must refuse, and the synthetic site data of the widget tests |
| `src/content/parts/` | The Markdown text of the 9 parts, with the `{{name: arg}}` lines. See its `AGENTS.md` |
| `src/lib/markdown.ts`, `nodes.ts`, `repo-links.ts`, `repo-files.ts` | `markdown.ts` renders Markdown to a tree with raw HTML off. `nodes.ts` turns the tree into plain nodes and each `{{name: arg}}` paragraph into a widget node. `repo-links.ts` links each repo file to GitHub and marks each verdict cell of a table as a badge, also in an aligned column. `repo-files.ts` finds the repo root |
| `src/lib/test-html.ts` | Test helpers: `html` writes nodes as HTML, and `withoutScope` removes the scope attributes of Astro from a rendered component |
| `src/lib/segments.ts` | Reads the title and the lead of a part, and renders its body to nodes |
| `src/features/<feature>/` | One folder for each feature, with its `AGENTS.md` and `TODO.md`. A feature maps the data to the props of the design system package |
| `vitest.config.ts` | Vitest with v8 coverage and a gate of 85%. It uses the Vite config of Astro (`getViteConfig`), so a test can render an `.astro` file with the Container API. The tests of `packages/ui/behaviours/`, of `packages/ui/workbench/theme-panel/` and each `*.dom.test.ts` file run in happy-dom |
| `astro.config.mjs` | Static output, the `site` and `base` of the GitHub Pages URL, and no inline style sheets. The integration `odere_ds/workbench` adds the `/design/` pages and `design/workbench.json`, with the CSP of `src/lib/csp.ts` |
| `playwright.config.ts`, `e2e/` | The browser tests of each built page. See `e2e/AGENTS.md` |
| `pack-fixture/` | A small Astro app with the integration `odere_ds/workbench`. `make web-pack-check` builds it, with `/design/`, from the packed file of `odere_ds` only |
| `packages/ui/` | The design system package `odere_ds`. Its public API is `index.ts` |
| `src/AGENTS.md`, `TODO.md` | The rules of `src/`, and the open items of `web/` |

- **Install:** `make web-setup` runs `pnpm install --frozen-lockfile`. Use the Node.js version of `.nvmrc` and the pnpm version of `packageManager`. Run a tool of the site with `pnpm exec`, for example `pnpm exec vitest run src/lib`.
- **No hidden dependency:** each package declares each package that its code imports. pnpm links only the declared packages into `node_modules/`. A package in a parent `node_modules/` can still resolve, so `packages/ui/package.test.ts` and `src/lib/package.test.ts` check each import against `package.json` in `make web-test`.
- **Pack check:** `make web-pack-check` packs `odere_ds` and builds `pack-fixture/` outside the repo. Thus the package needs nothing from `src/`.
- **Build:** `make web-build` writes the site into `dist/`. `dist/`, `node_modules/` and `.astro/` are not in Git.
- **Lint:** `make web-lint` runs ESLint, Stylelint, the Prettier check, `astro check` and the token lint of `src/`. `make check` runs it.
- **Test:** `make web-test` runs Vitest with coverage. A test file is `*.test.ts` beside its module. Each test title starts with a requirement ID, for example `R-S4 joins the parts`. `scripts/web_trace.py` checks the titles in `make lint-tests`.
- **Browser tests:** `make web-e2e` runs Playwright on the built site: axe, the CSP check, the behaviours and the JavaScript (JS) budget of 30 kilobytes (KB) gzip. Only on Linux CI, it also compares the visual baselines. CI runs it in the `web-e2e` task.
- **No comments:** `scripts/web_comments.py` finds a comment in a `.ts`, `.tsx`, `.mts`, `.astro`, `.css`, `.mjs`, `.js`, `.jsx` or `.cjs` file. `make lint-code` runs it.
- **Versions:** each version in `package.json` is exact. Change a version only with `pnpm add` or `pnpm update`, so the lock file changes too. `pnpm audit --audit-level=high` runs in the `privacy` task of CI.
- **CSP:** `make web-verify` builds the site, runs `make pii-scan`, runs `scripts/dist_pii.py` on `dist/` and runs `scripts/csp_check.py` on each page of `dist/`. A page fails on a missing or different CSP meta tag, or on one outside `<head>`. It also fails on inline code, a `style` attribute, an `on*` handler, a `srcdoc` attribute, a meta refresh or a repeated attribute. Only the `href` of an `<a>` can link to another host, and only an `<img>` can use a `data:` URL. `make check` runs it.
- **Rules:** the code has no comments. `packages/ui` imports nothing from `src/`. A page holds no number of its own.
