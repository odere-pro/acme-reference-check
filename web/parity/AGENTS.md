---
description: "The parity tests of the home page against the old page of site/: the text, the numbers and the first screen."
tags: [agents, design]
timestamp: 2026-12-15T12:23:11Z
---

# web/parity

**Bottom line:** these tests compare the new home page with the old page of `site/`. Each heading, table row and number of the old page must be on the new page. The first screen must differ by 1 percent or less in the dark mode and in the light mode. The widths are 1280, 1600 and 1920 pixels (px).

## Why

The new site replaces the old page on GitHub Pages. These tests show that the reader loses no text and no number, and that the page looks the same.

## How

| File | What it holds |
|---|---|
| `pages.ts` | Opens a page in one mode at one width. Collects the headings, the table rows and the numbers of `main`. Compares 2 screenshots pixel by pixel |
| `parity.test.ts` | The text test, one screenshot test for each width and each mode, and the checks of the gaps that card W17a fixed |

- **Run:** `make web-parity`. It builds the old page and the new site. Then `playwright.parity.config.ts` serves `web/dist` on port 4391 and `site/` on port 4392. Set `E2E_PORT` and `PARITY_PORT` to use other ports. The tests run on 1 worker, because the Python server drops requests under parallel load. A test stops when a request of a page fails, except the 3 diagrams that the old page does not find.
- **Text:** the tests ignore the white space, the hidden elements and the templates. A row of only dashes is a table separator that the old page shows by error, and the tests ignore it.
- **Hidden text:** the numbers come from the rendered text of `main`. A number in a closed or hidden part of the old page is not compared.
- **Pixels:** a pixel is different when one colour channel changes by more than 32 of 255. The viewport is 900 px high.
- **Gaps of W17a:** each case note holds its masked FHIR bundle. The headings `models-that-do-not-pass` and `why-each-pattern` have their ids. The mode switch is in a 900 px viewport at each width.
- **CI:** the `web-e2e` task runs `make web-parity` after `make web-e2e`.
- **Widgets:** the build stops on a widget with no component. The text test also fails when `{{` stays on the page.
- **Life:** these tests need the old generator. Remove this folder when the old generator goes.
