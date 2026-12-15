---
description: "The browser tests of the site: accessibility, the Content Security Policy (CSP), the behaviours and the JavaScript (JS) budget."
tags: [agents, design]
timestamp: 2026-12-15T10:31:33Z
---

# web/e2e

**Bottom line:** Playwright opens each built page in Chromium. A test fails on a serious or critical issue of the Web Content Accessibility Guidelines (WCAG) 2.2, level double A (AA). A test also fails on a console error, on a request to another host, or on more than 30 kilobytes (KB) of gzip JavaScript (JS).

## Why

Unit tests do not run the bundled scripts in a browser with the strict Content Security Policy (CSP) and Trusted Types. Only a browser shows a CSP violation, a broken behaviour or a contrast issue of the real theme.

## How

| File | What it checks |
|---|---|
| `pages.ts` | Finds each `index.html` in `web/dist`. It gives `watch` from `odere_ds/cli/probe.ts`, the same code as `ds check`. `watch` records each console error, each page error, each failed request and each request to a host that is not `127.0.0.1`. It stops the request to another host |
| `a11y.test.ts` | axe with the WCAG 2.2 AA tags on each page, in the dark mode and in the light mode. No serious or critical issue |
| `csp.test.ts` | Each page loads, switches the mode and clicks each filter with no CSP or Trusted Types violation |
| `home.test.ts` | A smoke test of the home page: the title, the CSP meta tag, the mode script and one `main` |
| `design.test.ts` | The design pages of `odere_ds/workbench`: the CSP `meta` element of each page, the `design/workbench.json` file, and each menu link opens a built page |
| `workbench.test.ts` | Each page of `dist/design/workbench.json`, in the dark mode and in the light mode: the page loads, axe with the WCAG 2.2 AA tags finds no violation of any impact, `watch` finds no problem, and the text of the accessible tree of `main` is equal to its stored file in `aria/`. The files in `aria/` must be exactly one for each page and mode. A page with no `main` element compares the tree of `body` |
| `aria/` | One accessible tree file for each design page and each mode, for example `design-components-badge-dark.yml`. `design-dark.yml` is the index |
| `behaviour.test.ts` | The `T` key and the mode button on `/design/`, the filters on `/design/patterns/filtered-table/` and Copy on `/design/patterns/code-copy/` |
| `panel.test.ts` | The key `D` opens the theme panel on `/design/` and on the home page. A change of a colour token and a space token shows in the computed style, with no CSP or Trusted Types violation. The `#design` address part opens the panel |
| `ds.test.ts` | `ds shot`, `ds diff` and `ds check` of `odere_ds` with a real browser: two shots of one page are equal, a shot in the dark mode is different, and `ds check` finds no problem on two built pages and a 404 on a missing page |
| `budget.test.ts` | The sum of the gzip sizes of the scripts of each page is 30 KB or less |

- **Run:** `make web-e2e`. It builds the site, then `playwright.config.ts` serves `web/dist` with `astro preview` on `127.0.0.1`, port 4391. Set `E2E_PORT` to use another port.
- **Browser:** install Chromium once with `npx playwright install chromium` in `web/`. CI installs it in the `web-e2e` task.
- **Update the tree files:** after a change to a design page, run `make web-build`, then `npx playwright test e2e/workbench.test.ts --update-snapshots=changed` in `web/`. A new page gets its files on a local run. CI writes no file. Delete the files of a removed page. Read the diff of `aria/` before the commit: each change must come from the change to the page.
- **Titles:** each test title starts with a requirement ID. `scripts/web_trace.py` checks the titles.
- **Data:** the tests use the synthetic data of the export only, and no outside host.
