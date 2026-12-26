---
description: "The ds command of odere_ds and the work loop ds serve."
tags: [agents, design]
timestamp: 2026-12-15T15:40:00Z
---

# cli

**Bottom line:** `ds serve` is the work loop of the design system. It runs the one build, serves `web/dist/` on `127.0.0.1` with the headers of GitHub Pages and builds again after a change. The work loop does not use `astro dev`.

## Why

Architecture decision record (ADR) [0026](../../../../docs/adr/0026-design-system-workbench.md) uses one build for the work loop and for GitHub Pages. Then each page in the work loop has the same strict Content Security Policy (CSP) as the site. The CSP is in the meta tag of each page, so the server sends no CSP header and does not change the page.

## How

| File | What it holds |
|---|---|
| `serve.ts` | `serve`: the first build, the static server, the watch, the build after a change and the build events. `commandBuild` runs a build command and gives its time and its exit code. `fsWatch` watches a folder tree and skips `node_modules`, `dist`, `.astro`, `coverage` and the built `tokens/tokens.css` |
| `ds.ts` | `run`: the subcommands `list`, `show <Name>` and `usage <Name>` of the `ds` command, each with `--json`. It sends `token`, `fixture`, `shot`, `diff` and `check` to their files |
| `token.ts` | `token`: the subcommands `token get <path>` and `token set <path> <value>` |
| `fixture.ts` | `fixture`: the subcommand `fixture add <Name> <fixture>` |
| `cli-ds.ts` | The command: the `bin` entry `ds` of `package.json` and `make ds ARGS="..."` run it. It uses `src/` in the current folder as the site |
| `shot.ts` | `shot`: the subcommand `ds shot`. It reads `design/workbench.json` from the running `ds serve` and writes a PNG of one page. `drive` opens the browser, runs one task and always closes the browser |
| `diff.ts` | `diff`: the subcommand `ds diff`. `decode` reads an 8-bit RGB or RGBA PNG with `node:zlib` |
| `check.ts` | `check`: the subcommand `ds check`. It checks each page in the dark mode and in the light mode, with 4 page and mode loads at the same time |
| `probe.ts` | The browser part, shared with `web/e2e/`: `chromium` gives a `Driver` with Playwright, and `open` sets the mode and loads a page. `watch` gives a code for each problem of a page, `axe` runs axe with `TAGS`, the WCAG 2.2 AA tags. `ds shot` and `ds check` start a real browser. In the tests, only `make web-e2e` starts one. `web/e2e/watch.ts` has its own copy of `watch` and `TAGS`, so the tests of the site do not need this package |
| `save.ts` | `saveTokens`: the route `POST /__ds/tokens`. It checks a new token set and writes `tokens/tokens.json`. `checkTokens` does the token build, the token lint and the contrast check. `writeFormatted` writes a file in Prettier form through `writeAtomic`: a temp file and a rename. `token.ts` uses the same check and the same write |
| `cli-serve.ts` | The command: `make ds-serve` runs it. It reads the base path from `web/astro.config.mjs`. The port is 4322, or the value of `--port`. Each build runs `pnpm run tokens` in the package, then `pnpm run build` in `web/`. It adds the save route |

- **Server:** only `127.0.0.1`, with `node:http`. Only the paths under the base path. The base path or a folder path with no `/` gets a 301 to the path with `/`. A missing file or a path out of `web/dist/` gets the status 404 and `404.html`. A file that the build removes during a request gets the status 503.
- **Headers:** the same as GitHub Pages: `Content-Type`, `Cache-Control: max-age=600`, `Access-Control-Allow-Origin: *`, `Last-Modified` and `ETag`.
- **Build again:** `fs.watch` watches the package and `web/src/`. A burst of changes in 300 ms gives one build. A change during a build gives one more build after it. A build that throws gives a failed event with the code 1, and the next change starts a new build.
- **Events:** `GET /__ds/events` sends one server-sent event for each build: `{"status":"ok","ms":N}` or `{"status":"failed","code":N,"ms":N}`. An event has no file content and no build output.
- **Routes:** the option `routes` adds a handler for a method and a path, for example `"POST /__ds/tokens"`. A route gets `changed()`, which starts a build after the debounce. A route that throws gives the status 500. The server sends the status 405 for each other method that is not `GET` or `HEAD`.
- **Save endpoint:** `POST /__ds/tokens` takes the full token set as one JSON object. It writes only `tokens/tokens.json`, and only after these checks pass:
  1. The `Host` header must be `127.0.0.1` with the port of the server, and the `Origin` header must be `http://` with the same host. Else the answer is 403.
  2. The `Content-Type` must be `application/json`. Else the answer is 415.
  3. The body must be 256 KiB or less. Else the answer is 413. A `Content-Length` over the limit gets 413 before the read. The body must be a JSON object, with an object for each set. Else the answer is 400.
  4. The token build, the token lint of the package and `web/src/`, and the contrast check must pass. Else the answer is 422 with the name of the check and the count of problems. `checkTokens` does these checks.
  5. The endpoint writes a new temp file with a random name in Prettier form, with the Prettier configuration of the repo. Then it renames the temp file to `tokens/tokens.json`. When the write or the rename fails, it removes the temp file and the answer is 500. It writes no other file. Then it starts a build, and the event endpoint gives the result.
- **Answers:** each answer of the save endpoint is a JSON object with a `result` code, for example `{"result":"saved"}`. An answer has no token value and no file content. The server does not check the `Host` header for a `GET`, because a static file needs no check.
- **`ds` command:**
  - `list` gives each component, layout and pattern with its page, and `--json` adds each page of `workbench.json`. The command reads the pattern names from `workbench/patterns/` and the guideline pages from `docs/`. A test compares its pages with the pages of `workbench.json`.
  - The command runs under plain Node. It imports no file with `import.meta.glob`, and a test runs it with Node to prove this.
  - `show <Name>` gives the kind, the page, the folder, the fixture names, the props from `X.types.ts` and the Bottom line of the folder `AGENTS.md`.
  - `usage <Name>` reads each `.astro`, `.ts` and `.tsx` file of the site with the TypeScript compiler. It finds each import of the component from `odere_ds`, also with an alias or on more than one line. Then it finds each line with the tag of the local name. A component of the same name from another file does not count. A type-only import does not count. The scan is `importsOf` of `workbench/component/site-uses.ts`, the same scan as the component pages.
  - `shot <page> [--width 375|768|1280] [--mode dark|light] [--out file]` writes a full-page Portable Network Graphics (PNG) image of one page from a running `ds serve`. The defaults are 1280 and `light`. The viewport height is 800, the same as the visual baselines of W25.
  - A page without `/` at the start is a page of `workbench.json`, for example `components/badge/` or `""` for the index. A page with `/` at the start is a site page from the base path, for example `/docs/system-design/`.
  - The default file name of `shot` is `shot-<path>-<width>-<mode>.png` in the current folder. The output is the file path and the size of the image. A page with a status that is not 200 gives the code 1 and writes no file.
  - `diff <a.png> <b.png>` gives the count and the share of changed pixels. A pixel changes when one channel changes. The limit is 1%, the same as `maxDiffPixelRatio` of the W25 baselines. A share above 1% gives the code 1. Two images of different sizes give the share 100%. The output has the counts, the share and the sizes, and no image content.
  - `check [page...] [--json]` checks each page, or each page of `workbench.json` when no page is given. The pages have the same form as for `shot`. Each page loads in the dark mode and in the light mode.
  - A finding of `check` is a code and a count for one page and one mode. `status-N` is a page status that is not 200. `axe:<rule>` is an axe rule of the Web Content Accessibility Guidelines (WCAG) 2.2, level double A (AA). The other codes are `csp`, `trusted-types`, `console-error`, `console-warning`, `page-error`, `http-N` and `outside-host`.
  - The output of `check` has the page paths, the codes and the counts only, and no page text. `--json` gives `{"pages":N,"findings":[{"page","mode","code","count"}]}`. A finding gives the code 1. No page to check gives the code 2. A rebuild of `ds serve` during a check can give findings, so check again after the build event.
  - Each axe rule with a violation counts as 1, for each impact. Thus `ds check` is the same as `workbench.test.ts` and stricter than `a11y.test.ts` on a site page.
  - A page with a status that is not 200 gives only its `status-N` finding. A page that the browser cannot load gives `load-failed`, and the check goes on with the other pages.
  - `csp` and `trusted-types` come from the console text of Chromium, for example `violates the following Content Security Policy`. A change of this text in Chromium needs a change of `consoleCode`.
  - The command imports Playwright and `@axe-core/playwright` only when it starts a browser. Both are devDependencies and optional peer dependencies of `odere_ds`: see the dependency rule in [../AGENTS.md](../AGENTS.md). Run `pnpm exec playwright install chromium` in `web/` once.
  - `shot` gives the code 2 when no `ds serve` answers in 5 seconds or `workbench.json` does not load. It also gives the code 2 for a page not in `workbench.json`, a missing folder of the file, and no browser. A browser error gives the code 2 and the browser closes.
  - `shot` uses the `ds serve` at `http://127.0.0.1:4322` with the base path of `web/astro.config.mjs`. Set `DS_URL` to use another URL. `check` uses the same URL. The path of `--out` and the paths of `diff` start at the current folder. `make ds` runs in `web/`.
  - The output has names, paths, line numbers and codes only. It has no fixture value and no file text.
  - `token get <path>` gives the type and the value of one token. The path has the names of the token tree with a `.` between them, for example `mode-light.color.accent`. A path to a group, a path with a `$` name or an unknown path is bad use.
  - `token set <path> <value>` changes the value of one token. When the old value is a string, the new value is the text. Else the command parses the value as JSON.
  - The new value must have the same kind as the old value: a string, a number or a list that is not empty. A string must not have `;`, `{`, `}`, `<` or `>`, but a reference such as `{core.space.1}` is correct. Else the value is bad use.
  - `token set` obeys red line RL-7. `checkTokens` checks the new set and lints the package and the site folder. Only then `writeFormatted` writes `tokens/tokens.json`. A failed check gives the code 1, the name of the check and the count, and the file does not change. The output has no token value. A missing or bad `tokens.json` is bad use.
  - `fixture add <Name> <fixture>` adds a fixture to `X.fixtures.ts` of the component. The fixture name has lower case letters and digits, with one `-` between parts. The command finds the `fixtures` object with the TypeScript compiler, also with `satisfies` or `as const`. It adds a copy of the `default` fixture at the end.
  - Then `fixture add` formats the file with Prettier and runs `pnpm run typecheck` (`astro check`) in the package. The command does not show the output of `astro check`, because it can hold fixture text. Run `pnpm run typecheck` in the package to see the problems.
  - When `astro check` fails or stops, or on `SIGINT` or `SIGTERM` during the check, `fixture add` writes the old file again. A failed check gives the code 1. A used name, a bad name or a component with no `default` fixture is bad use.
  - The output of `fixture add` gives the new page and its 2 tree files in `web/e2e/aria/`. Write the tree files as [web/e2e/AGENTS.md](../../../e2e/AGENTS.md) tells.
  - The exit code is 0 for a result and 2 for bad use, for example an unknown name or no site folder. The code 1 is for a failed check, a status that is not 200 in `shot`, or a share above 1% in `diff`.
  - An error that a step throws gives the code 1 and `ds: failed` with the error code only, for example `ds: failed ENOENT`. The output has no error message, because a message can hold file text.
  - Node does not strip the types of a file under `node_modules`. Thus the `bin` entry runs in this repo, where `odere_ds` is a link to the package folder. The `files` list of `package.json` does not hold `cli/`, so a packed copy has no `ds` command. It needs a JavaScript build of the command first.
- **Gate:** `make ds-serve ARGS="--once"` builds, serves, sends one request to the base path and stops. It fails when the build fails or the status is not 200.
- **Tests:** each test title starts with `R-S6`. The tests use a temp folder, a temp copy of `tokens.json`, a fake build, a fake watch and a fake `astro check`. They do not run `astro build` and do not change the files of the package. The `shot` tests use a temp server on `127.0.0.1` and a fake `Driver`. The `diff` tests make small PNG files in the test. Only `web/e2e/ds.test.ts` starts a real browser.
