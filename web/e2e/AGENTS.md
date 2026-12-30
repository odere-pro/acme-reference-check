---
description: "The browser tests of the site: accessibility, the Content Security Policy (CSP), the behaviours, the JavaScript (JS) budget, and the visual baselines."
tags: [agents, design]
timestamp: 2026-12-15T10:31:33Z
---

# web/e2e

**Bottom line:** Playwright opens each built page in Chromium. A test fails on an issue of the Web Content Accessibility Guidelines (WCAG) 2.2, level double A (AA). Only a serious or critical issue fails. A test also fails on a console error, on a request to another host, or on more than 30 kilobytes (KB) of gzip JavaScript (JS).

## Why

Unit tests do not run the bundled scripts in a browser with the strict Content Security Policy (CSP) and Trusted Types. Only a browser shows a CSP violation, a broken behaviour or a contrast issue of the real theme.

## How

| File | What it checks |
|---|---|
| `pages.ts` | Finds each `index.html` in `web/dist`. |
| `watch.ts` | `watch` records each console error and warning, each page error, each answer with a status of 400 or more, and each request to a host that is not `127.0.0.1`. It stops the request to another host. `TAGS` has the WCAG 2.2 AA tags of axe. |
| `watch.test.ts` | `watch` reports a missing file, a CSP violation, a Trusted Types violation and another host |
| `mode.ts` | The one place for the details of the dark mode and the light mode: the attribute on `html`, the storage key, the mode key and the name of the mode button. A move to another design system changes only this file for the mode |
| `tags.ts` | Gives the Playwright tags of each test: `@page:<slug>` for each page that the test opens. The slug is the path of the page with `-` between the parts, for example `docs-test-plan`. The slug of the home page is `home` |
| `a11y.test.ts` | axe with the WCAG 2.2 AA tags on each page, in the dark mode and in the light mode. No serious or critical issue |
| `csp.test.ts` | Each page loads, switches the mode with each mode button and clicks each visible filter with no CSP or Trusted Types violation |
| `home.test.ts` | A smoke test of the home page: the title, the CSP meta tag, the mode script and one `main` |
| `site-visual.test.ts` | A screenshot of the first 800 px of each site page, 1280 px wide, in the dark mode and in the light mode. Also the print view of the home page and of the system design page, and each diagram of `docs/diagrams/` on the home page in the two modes. A diagram fails on a difference of more than 0.1% of the pixels, because a wrong line colour changes less than 1% |
| `visual.ts` | The helpers of the visual test: the file names, the sizes and `open`. The visual test runs only on Linux CI, on the pinned `ubuntu-24.04` image, because the font rendering of each machine differs. `toHaveScreenshot` fails on a difference of more than 1% of the pixels, if the test sets no other limit. A visual test also fails on each problem that `watch` finds, so a page without its style sheet does not become a baseline |
| `__snapshots__/` | The visual baselines that Linux CI made, for example `home-1280-light.png` and `home-figure-data-flow-1280-dark.png`. A file of a page or a diagram that is gone makes the test fail |
| `behaviour.test.ts` | The behaviours of the home page, and the list of a docs page that scrolls behind the column button: the mode button and the saved mode, the mode key, the case filters and their count, a case row, Copy and its place in the code block, the language label, a command button in a sentence, the role chips of the FAQ, the landing area and its glow, the start cards, the goal badges, the latency chart, the callouts, the keys, the mark of a link to a new tab, the look of a FAQ answer, the number of each part title, the section numbers of the contents list, the sticky table head, the groups of the make targets, the large diagram, the print view, also while the left column is closed, the text size of 14 px, the search, also while the left column is closed, the number and the link of each section title, the one-line table heads, the glass bar, the part counter, the contents list, the side columns, the one-line items of the side lists, the API reference, the MCP part and the absence of CSV files. The tests select by role and visible text, not by a class or a `data-*` name of the design system. Thus they stay the same when the design system changes |
| `width.test.ts` | On each page, each block of the main column has the full width of the column, at 1920, 1440 and 375 px |
| `tables.test.ts` | On each page, a link of 14 characters or less in a table stays on one line, for example `ADR 0009`. The test opens each page at 1440, 768 and 375 px. On the system design page, a column of short cells takes only the width of its text |
| `budget.test.ts` | The sum of the gzip sizes of the scripts of each page is 30 KB or less |

- **Run:** `make web-e2e`. `E2E_ARGS` passes more options to Playwright, for example `E2E_ARGS="--shard=1/2"`, as CI does. It builds the site, then `playwright.config.ts` serves `web/dist` with `astro preview` on `127.0.0.1`, port 4391. Set `E2E_PORT` to use another port.
- **Tags:** each test has the tags of `tags.ts`. The tags are not in the title, so the names of the baseline files do not change. `make web-e2e-changed` runs only the tags of `out/plan.json`: all tests when the plan is full or missing, and no test when the list is empty. To run one page, use `pnpm exec playwright test --grep "@page:docs-dx(?=\s|$)"` in `web/`.
- **Browser:** install Chromium once with `pnpm exec playwright install chromium` in `web/`. CI installs it in the `web-e2e` task.
- **Titles:** each test title starts with a requirement ID. `scripts/web_trace.py` checks the titles.
- **Data:** the tests use the synthetic data of the export only, and no outside host.

### Update the visual baselines

A change to the look of a page also changes its baselines. Only Linux CI makes them. CI never commits a file.

1. Delete the old files of each changed page from `__snapshots__/`, then push.
2. The `web-e2e` task of CI fails. Each of its 2 shards writes the missing baselines and attaches them to the run as the `visual-baselines-1` and `visual-baselines-2` artifacts.
3. Download them: `gh run download <run-id> -p 'visual-baselines-*' -D /tmp/baselines`, then copy `/tmp/baselines/*/*.png` into `web/e2e/__snapshots__/`.
4. Look at each image, then commit the images. The reviewer reads each changed image.

A change to the site data also changes the baselines of the site pages. The `e2e-results-<shard>` artifacts hold the actual image and the difference image of each failed comparison. Delete the files of a removed page.
