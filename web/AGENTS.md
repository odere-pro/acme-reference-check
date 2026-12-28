---
description: "The Astro site: the pages, the layouts and the features of the presentation site."
tags: [agents, design]
timestamp: 2026-12-15T00:55:08Z
---

# web

**Bottom line:** `web/` holds the static Astro build of the presentation site. Its look comes from the npm package `ui-components-kit`. GitHub Pages deploys `web/dist`.

## Why

Architecture decision record (ADR) [0025](../docs/adr/0025-astro-site-and-design-system.md) moves the site to Astro. A static build gives pages with no inline code, so a strict Content Security Policy (CSP) can apply. ADR [0027](../docs/adr/0027-site-uses-ui-components-kit.md) takes the look from a public package, so this repo holds the case study only.

## How

| File | What it holds |
|---|---|
| `.nvmrc` | The Node.js version: 26, the active long-term support (LTS) line |
| `package.json`, `pnpm-lock.yaml` | The exact versions of the tools, and the pnpm version in `packageManager` |
| `pnpm-workspace.yaml` | The install rules of pnpm: exact versions on add, a stop on a wrong Node.js version or a missing peer dependency, no build script of a dependency, and no wait of 24 hours for a new version of `@odere-pro/ui-components-kit-*` (ADR 0027). `allowBuilds` is the allow list of build scripts. It is empty, because no dependency needs its build script |
| `.npmrc` | The registry. pnpm reads only the registry and the login keys from this file, so the install rules are in `pnpm-workspace.yaml` |
| `tsconfig.json` | TypeScript in the strictest mode of Astro |
| `eslint.config.mjs` | ESLint: the Astro rules, the strict TypeScript rules, no unsafe HTML, no `innerHTML` and no `set:html` |
| `.stylelintrc.json`, `.stylelintignore`, `.prettierrc.json`, `.prettierignore` | Stylelint with the standard rules, and Prettier with the Astro plugin. An `overrides` entry applies RL-3 to the style blocks of `src/`: no colour value and no length unit of its own. `src/lib/stylelint.test.ts` tests it, and `src/TODO.md` lists each exception. The ignore files skip the build output and the generated data, so a second `make check` in one checkout does not fail |
| `src/lib/url.ts` | `withBase`: joins the base path of the site and a page path |
| `src/layouts/Frame.astro` | The frame of each page: the `head` with the Content Security Policy (CSP) meta tag as the first element after the charset, and the `body` |
| `src/layouts/SideColumns.astro`, `side-columns.ts`, `side-columns.css` | The width of the side columns. Each column has a button that closes it. Its icon shows a page with a side panel: the panel is full when the column is open and empty when it is closed. Each column also has an edge that changes its width: drag it, click it for the next width, or use the arrow keys, Home and End. The frame of the focus shows on an edge only for the keyboard, not after a drag. The width is a share from 0 to 100 of a range that the CSS sets from the space tokens. At the first width, each item of the home page fits on one line. The browser storage keeps `site-<side>-share` and `site-<side>-closed`. The controls show only from 894 px, and those of the right column only from 1280 px: 14 px more than the limits of the Frame, because the scrollbar makes the Frame narrower than the window. While the left column is closed, the home page shows the label of the synthetic data at the top of the main column. `side-columns.dom.test.ts` tests the script |
| `src/layouts/site-frame.css` | The layout rules that the site adds to the Frame: the bar at the top of a narrow page, the size of 14 px for code, labels and small text, the menu of a part when the contents column is hidden, the hidden contents list under 1266 pixels (px), and print. On a wide page, each item of a side list stays on one line, and a longer item ends in "…". A part with the focus has no outline of its own, because the Part puts the focus ring on its title. On a wide page, a link target stops below the top edge. The bar at the top of a narrow page is glass: the page shows through it with a blur. With `prefers-reduced-transparency`, the bar is solid |
| `src/lib/kit-tokens.test.ts` | Checks that each `--ui-` name of a site style is a token of `ui-components-kit` |
| `src/lib/csp.ts` | The CSP of architecture decision record (ADR) 0025 |
| `public/theme-init.js` | Sets the saved mode, the saved width and the saved state of each side column before the first paint. It also moves the mode that the old site saved. An external file, because the CSP allows no inline script |
| `public/favicon.svg`, `public/favicon.ico` | The icon of the site. `layouts/Frame.astro` links both |
| `src/pages/index.astro` | The one page of the presentation: the Frame of `ui-components-kit` with the search of `features/search`, the PartNav, the ProgressBar, the author links and the ModeSwitch on the left, each part of `features/presentation/home.ts` in the main column, and one Toc for each part on the right. The main column starts with a landing area: the PageTitle of the kit with the site name and the lead of the first part, and the start cards. Its glow is about one window high and lies behind the text. Each part title starts with its number, such as "1.". The Part of the kit takes only text as its title, so the page writes that markup with the style of the kit. Each section title shows its number, such as 1.2, and a link `#` to its own ID. The Toc shows the same section numbers. `features/presentation/page.test.ts` tests the page |
| `src/pages/openapi.json.ts` | The OpenAPI schema of the code as a file of the site. The `{{openapi}}` widget links it |
| `src/pages/diagrams/[name].svg.ts` | Each SVG of `docs/diagrams/` as a file of the site: the source files that links open. The pages draw each diagram inline with the `{{diagram}}` widget. `features/presentation/diagrams.test.ts` tests it |
| `src/content.config.ts`, `src/pages/docs/[...slug].astro` | The collections of `docs/` and `docs/adr/`, and one page for each doc. See `src/features/docs-pages/AGENTS.md` |
| `src/data/` | `schema.ts` and `load.ts`: the Zod schemas of the site data. `index.ts` loads the data, and `pages/index.astro` imports it, so a missing file, an extra file or bad data stops the build. Each page that uses the site data imports it from `src/data`. Do not remove the import in `pages/index.astro`: it is the build gate. `scripts/site_export.py` writes the JSON files here. They are not in Git. The site does not publish or link a CSV file. `tests/fixtures/` holds a synthetic test personal identity number, which the schema must refuse, and the synthetic site data of the widget tests |
| `src/content/parts/` | The Markdown text of the 6 parts, with the `{{name: arg}}` lines. See its `AGENTS.md` |
| `src/lib/markdown.ts`, `nodes.ts`, `repo-links.ts`, `repo-files.ts` | `markdown.ts` renders Markdown to a tree with raw HTML off. `nodes.ts` turns the tree into plain nodes and each `{{name: arg}}` paragraph into a widget node. It puts a short ID or file name in a `nowrap` span, and gives a table cell of 32 characters or less the class `nowrap`. Each one thus stays on one line. A longer cell gets the class `long`. `repo-links.ts` links each repo file to GitHub and marks each verdict cell of a table as a badge, also in an aligned column. `repo-files.ts` finds the repo root |
| `src/lib/highlight.ts` | Colours each `bash`, `json` and `python` code block at build time with Shiki. It gives classes, because the CSP refuses inline styles. The build stops when the colours change the text of a block. The first run of each language is slow, and Shiki leaves a line with no colour after 500 ms. Thus the first block of a language runs two times |
| `src/lib/test-html.ts` | Test helpers: `html` writes nodes as HTML, and `withoutScope` removes the scope attributes of Astro from a rendered component |
| `src/lib/build-stamp.ts` | The short ID and the date of the last commit for the footer. With no Git, the footer shows no stamp |
| `src/lib/site-name.ts` | The one name of the site: the tab, the brand link, the footer and the tags of a shared link |
| `src/lib/segments.ts` | Reads the title and the lead of a part, and renders its body to nodes |
| `src/features/<feature>/` | One folder for each feature, with its `AGENTS.md` and `TODO.md`. A feature maps the data to the props of the components of `ui-components-kit` |
| `vitest.config.ts` | Vitest with v8 coverage and a gate of 85%. It uses the Vite config of Astro (`getViteConfig`), so a test can render an `.astro` file with the Container API. Each `*.dom.test.ts` file runs in happy-dom |
| `astro.config.mjs` | Static output, the `site` and `base` of the GitHub Pages URL, and no inline style sheets. |
| `playwright.config.ts`, `e2e/` | The browser tests of each built page. See `e2e/AGENTS.md` |
| `src/AGENTS.md`, `TODO.md` | The rules of `src/`, and the open items of `web/` |

- **Install:** `make web-setup` runs `pnpm install --frozen-lockfile`. Use the Node.js version of `.nvmrc` and the pnpm version of `packageManager`. Run a tool of the site with `pnpm exec`, for example `pnpm exec vitest run src/lib`.
- **No hidden dependency:** `package.json` declares each package that the code imports. pnpm links only the declared packages into `node_modules/`. A package in a parent `node_modules/` can still resolve, so `src/lib/package.test.ts` checks each import against `package.json` in `make web-test`.
- **Build:** `make web-build` writes the site into `dist/`. `dist/`, `node_modules/` and `.astro/` are not in Git.
- **Lint:** `make web-lint` runs ESLint, Stylelint, the Prettier check and `astro check`. `make check` runs it.
- **Test:** `make web-test` runs Vitest with coverage. A test file is `*.test.ts` beside its module. Each test title starts with a requirement ID, for example `R-S4 joins the parts`. `scripts/web_trace.py` checks the titles in `make lint-tests`.
- **Browser tests:** `make web-e2e` runs Playwright on the built site: axe, the CSP check, the behaviours and the JavaScript (JS) budget of 30 kilobytes (KB) gzip. Only on Linux CI, it also compares the visual baselines. CI runs it in the `web-e2e` task.
- **No comments:** `scripts/web_comments.py` finds a comment in a `.ts`, `.tsx`, `.mts`, `.astro`, `.css`, `.mjs`, `.js`, `.jsx` or `.cjs` file. `make lint-code` runs it.
- **Versions:** each version in `package.json` is exact. Change a version only with `pnpm add` or `pnpm update`, so the lock file changes too. `pnpm audit --audit-level=high` runs in the `privacy` task of CI.
- **CSP:** `make web-verify` builds the site, runs `make pii-scan`, runs `scripts/dist_pii.py` on `dist/` and runs `scripts/csp_check.py` on each page of `dist/`. A page fails on a missing or different CSP meta tag, or on one outside `<head>`. It also fails on inline code, a `style` attribute, an `on*` handler, a `srcdoc` attribute, a meta refresh or a repeated attribute. Only the `href` of an `<a>` can link to another host, and only an `<img>` can use a `data:` URL. `make check` runs it.
- **Rules:** the code has no comments. A page holds no number of its own.
