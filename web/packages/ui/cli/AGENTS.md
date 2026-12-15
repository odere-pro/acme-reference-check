---
description: "The ds command of odere_ds: ds serve builds the site, serves web/dist on 127.0.0.1 and builds again after a change."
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
| `serve.ts` | `serve`: the first build, the static server, the watch, the build after a change and the build events. `commandBuild` runs a build command and gives its time and its exit code. `fsWatch` watches a folder tree and skips `node_modules`, `dist`, `.astro` and `coverage` |
| `cli-serve.ts` | The command: `make ds-serve` runs it. It reads the base path from `web/astro.config.mjs` and runs `npm run build` in `web/` |

- **Server:** only `127.0.0.1`, with `node:http`. Only the paths under the base path. The base path or a folder path with no `/` gets a 301 to the path with `/`. A missing file or a path out of `web/dist/` gets the status 404 and `404.html`. A file that the build removes during a request gets the status 503.
- **Headers:** the same as GitHub Pages: `Content-Type`, `Cache-Control: max-age=600`, `Access-Control-Allow-Origin: *`, `Last-Modified` and `ETag`.
- **Build again:** `fs.watch` watches the package and `web/src/`. A burst of changes in 300 ms gives one build. A change during a build gives one more build after it. A build that throws gives a failed event with the code 1, and the next change starts a new build.
- **Events:** `GET /__ds/events` sends one server-sent event for each build: `{"status":"ok","ms":N}` or `{"status":"failed","code":N,"ms":N}`. An event has no file content and no build output.
- **Routes:** the option `routes` adds a handler for a method and a path, for example `"POST /__ds/tokens"`. Card W26b adds the save endpoint in `save.ts` through this option. A route that throws gives the status 500. The server sends the status 405 for each other method that is not `GET` or `HEAD`.
- **Save endpoint:** the server does not check the `Host` header. A `GET` of a static file needs no check. The save endpoint of W26b must check the `Host` and the `Origin` headers.
- **Gate:** `make ds-serve ARGS="--once"` builds, serves, sends one request to the base path and stops. It fails when the build fails or the status is not 200.
- **Tests:** each test title starts with `R-S6`. The tests use a temp folder, a fake build and a fake watch. They do not run `astro build`.
