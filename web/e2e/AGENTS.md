---
description: "The browser tests of the site: accessibility, the Content Security Policy (CSP), the behaviours, the JavaScript (JS) budget, the visual baselines and the ds command."
tags: [agents, design]
timestamp: 2026-12-15T10:31:33Z
---

# web/e2e

**Bottom line:** Playwright opens each built page in Chromium. A test fails on an issue of the Web Content Accessibility Guidelines (WCAG) 2.2, level double A (AA). On a site page, only a serious or critical issue fails. On a design page, each issue fails. A test also fails on a console error, on a request to another host, or on more than 30 kilobytes (KB) of gzip JavaScript (JS).

## Why

Unit tests do not run the bundled scripts in a browser with the strict Content Security Policy (CSP) and Trusted Types. Only a browser shows a CSP violation, a broken behaviour or a contrast issue of the real theme.

## How

| File | What it checks |
|---|---|
| `pages.ts` | Finds each `index.html` in `web/dist`. `sitePages` has the pages that are not design pages |
| `watch.ts` | `watch` records each console error and warning, each page error, each answer with a status of 400 or more, and each request to a host that is not `127.0.0.1`. It stops the request to another host. `TAGS` has the WCAG 2.2 AA tags of axe. `packages/ui/cli/probe.ts` keeps its own copy for `ds check`, because the package imports nothing from outside its folder |
| `watch.test.ts` | `watch` reports a missing file, a CSP violation, a Trusted Types violation and another host |
| `mode.ts` | The one place for the details of the dark mode and the light mode: the attribute on `html`, the storage key, the mode key and the name of the mode button. A move to another design system changes only this file for the mode |
| `tags.ts` | Gives the Playwright tags of each test: `@page:<slug>` for each page that the test opens, and `@ds:<name>` for each `odere_ds` component or layout of that page. The slug is the path of the page with `-` between the parts, for example `design-components-badge`. The slug of the home page is `home`. The `@ds:` names come from `design/workbench.json`. Each name must be a folder of `packages/ui/components/` or `packages/ui/layouts/` |
| `a11y.test.ts` | axe with the WCAG 2.2 AA tags on each page, in the dark mode and in the light mode. No serious or critical issue |
| `csp.test.ts` | Each page loads, switches the mode with each mode button and clicks each filter with no CSP or Trusted Types violation |
| `home.test.ts` | A smoke test of the home page: the title, the CSP meta tag, the mode script and one `main` |
| `design.test.ts` | The design pages of `odere_ds/workbench`: the CSP `meta` element of each page, the `design/workbench.json` file, and each menu link opens a built page |
| `workbench.test.ts` | Each page of `dist/design/workbench.json`, in the dark mode and in the light mode: the page loads, axe with the WCAG 2.2 AA tags finds no violation of any impact, `watch` finds no problem, and the text of the accessible tree of `main` is equal to its stored file in `aria/`. The files in `aria/` must be exactly one for each page and mode. A page with no `main` element compares the tree of `body` |
| `aria/` | One accessible tree file for each design page and each mode, for example `design-components-badge-dark.yml`. `design-dark.yml` is the index |
| `workbench-visual.test.ts` | A screenshot of each page of `dist/design/workbench.json`, 1280 pixels (px) wide, in the dark mode and in the light mode. A fixture page is also 375 and 768 px wide. Also the hover state and the focus state of each component that has a link, a button or a field in its first fixture, and the print view of the print page. A page shows 2400 px or less of its height, so the files stay small. A fixture page shows only the box of its content and a margin of 16 px, so a change to a small component is more than 1% of the image. The hover and focus images also show only that box |
| `site-visual.test.ts` | A screenshot of the first 800 px of each site page, 1280 px wide, in the dark mode and in the light mode. Also the print view of the home page and of the system design page, and each diagram of `docs/diagrams/` on the home page in the two modes. A diagram fails on a difference of more than 0.1% of the pixels, because a wrong line colour changes less than 1% |
| `visual.ts` | The shared parts of the two visual tests: the file names, the sizes and `open`. The visual tests run only on Linux CI, on the pinned `ubuntu-24.04` image, because the font rendering of each machine differs. `toHaveScreenshot` fails on a difference of more than 1% of the pixels, if the test sets no other limit. A visual test also fails on each problem that `watch` finds, so a page without its style sheet does not become a baseline |
| `__snapshots__/` | The visual baselines that Linux CI made, for example `design-components-badge-default-375-dark.png`, `home-1280-light.png` and `home-figure-data-flow-1280-dark.png`. A file of a page or a diagram that is gone makes the test fail |
| `behaviour.test.ts` | The behaviours of the home page: the mode button and the saved mode, the mode key, the case filters and their count, a case row, Copy, the part counter, the contents list and the CSV downloads. The tests select by role and visible text, not by a class or a `data-*` name of the design system. Thus they stay the same when the design system changes |
| `panel.test.ts` | The key `D` opens the theme panel on `/design/` and on the home page. A change of a colour token and a space token shows in the computed style, with no CSP or Trusted Types violation. The `#design` address part opens the panel |
| `ds.test.ts` | `ds shot`, `ds diff` and `ds check` of `odere_ds` with a real browser: two shots of one page are equal, a shot in the dark mode is different, and `ds check` finds no problem on two built pages and a 404 on a missing page |
| `budget.test.ts` | The sum of the gzip sizes of the scripts of each page is 30 KB or less |

- **Run:** `make web-e2e`. `E2E_ARGS` passes more options to Playwright, for example `E2E_ARGS="--shard=1/2"`, as CI does. It builds the site, then `playwright.config.ts` serves `web/dist` with `astro preview` on `127.0.0.1`, port 4391. Set `E2E_PORT` to use another port.
- **Tags:** each test has the tags of `tags.ts`. The tags are not in the title, so the names of the baseline files and the tree files do not change. `make web-e2e-changed` runs only the tags of `out/plan.json`: all tests when the plan is full or missing, and no test when the list is empty. To run one component, use `pnpm exec playwright test --grep "@ds:Badge(?=\s|$)"` in `web/`.
- **Browser:** install Chromium once with `pnpm exec playwright install chromium` in `web/`. CI installs it in the `web-e2e` task.
- **Update the tree files:** after a change to a design page, run `make web-build`, then `pnpm exec playwright test e2e/workbench.test.ts --update-snapshots=changed` in `web/`. A new page gets its files on a local run. CI writes no tree file. Delete the files of a removed page. Read the diff of `aria/` before the commit: each change must come from the change to the page.
- **Titles:** each test title starts with a requirement ID. `scripts/web_trace.py` checks the titles.
- **Data:** the tests use the synthetic data of the export only, and no outside host.

### Update the visual baselines

A change to the look of a page also changes its baselines. Only Linux CI makes them. CI never commits a file.

1. Delete the old files of each changed page from `__snapshots__/`, then push.
2. The `web-e2e` task of CI fails. Each of its 2 shards writes the missing baselines and attaches them to the run as the `visual-baselines-1` and `visual-baselines-2` artifacts.
3. Download them: `gh run download <run-id> -p 'visual-baselines-*' -D /tmp/baselines`, then copy `/tmp/baselines/*/*.png` into `web/e2e/__snapshots__/`.
4. Look at each image, then commit the images. The reviewer reads each changed image.

A change to the site data also changes the baselines of the site pages. The `e2e-results-<shard>` artifacts hold the actual image and the difference image of each failed comparison. Delete the files of a removed page.
