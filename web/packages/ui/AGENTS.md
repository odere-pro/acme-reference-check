---
description: "The design system package odere_ds: the tokens, the theme, the components, the layouts and the behaviours."
tags: [agents, design]
timestamp: 2026-12-15T00:55:08Z
---

# odere_ds

**Bottom line:** this package holds the look of the site. It imports nothing from `web/src/` and holds no project word, number or repo path. Its public API is `index.ts`.

## Why

Architecture decision record (ADR) [0025](../../../docs/adr/0025-astro-site-and-design-system.md) keeps the design system apart from the site. Then other projects can use it, and the package can move to its own repo with no code change. A designer can apply a new look when they change `tokens/tokens.json` only.

## How

| Folder or file | What it holds |
|---|---|
| `tokens/` | The design tokens in Design Tokens Community Group (DTCG) form, the build to `tokens.css` and the token lint. See [tokens/AGENTS.md](tokens/AGENTS.md) |
| `theme/` | The global theme: fonts, base styles, type, code classes and print. See [theme/AGENTS.md](theme/AGENTS.md) |
| `behaviours/` | The headless logic of the components. See [behaviours/AGENTS.md](behaviours/AGENTS.md) |
| `components/` | One folder for each component. See [components/AGENTS.md](components/AGENTS.md) |
| `layouts/` | The page frame, the parts, the sections and the document page. See [layouts/AGENTS.md](layouts/AGENTS.md) |
| `workbench/` | The Astro integration `odere_ds/workbench`: the design pages and the `workbench.json` data. See [workbench/AGENTS.md](workbench/AGENTS.md) |
| `cli/` | The `ds` command and `ds serve`, for people and agents. See [cli/AGENTS.md](cli/AGENTS.md) |
| `docs/` | The guideline text of the guideline pages. See [docs/AGENTS.md](docs/AGENTS.md) |
| `package.json`, `tsconfig.json`, `vitest.config.ts` | The package data with the `bin` entry `ds`, the TypeScript config and the Vitest config |
| `index.ts` | The public API. Another package imports only from this file and from the paths in `exports` of `package.json` |
| `CHANGELOG.md` | The changes of each version. The version follows semantic versioning (semver) |

## Rules

- **Tokens only:** a style uses only the `--ui-` variables of `tokens.css`. Each `var(--ui-*)` must have a token.
- **No project facts:** text and numbers come in through props and slots.
- **Tests:** each test title starts with `R-S6`. Tests use no outside network. A test server listens on `127.0.0.1` only.
- **Dependencies:** the package has no `dependencies`. Each package that its code imports is a devDependency for the work in this repo. A package that the code needs in the site that uses `odere_ds` is also a peer dependency, so the site installs it:
  - `astro`: the components, the layouts and the workbench.
  - `typescript`: the workbench reads each `X.types.ts` with the TypeScript compiler API in the build of the site.
  - `prettier` (optional): the `ds` command formats the files that it writes.
  - `@playwright/test` and `@axe-core/playwright` (optional): `ds shot` and `ds check` start a browser.

## Commands

| Command | What it does |
|---|---|
| `pnpm run tokens` | Writes `tokens/tokens.css` from `tokens/tokens.json` |
| `pnpm run lint:tokens` | Finds each `var(--ui-*)` that has no token |
| `pnpm test` | Runs the Vitest tests |
| `pnpm run typecheck` | Runs `astro check` on the package |

## Apply a new design

1. In Figma Tokens Studio, export the tokens as one file, in the multi-set form, in Design Tokens Community Group (DTCG) format.
2. Keep the set names: `core`, `mode-dark`, `mode-light`, `print` and the `screen-` sets. Keep the token paths. A new path needs a new `var(--ui-*)` in a component.
3. Replace `tokens/tokens.json` with the exported file.
4. Run `pnpm run tokens` to write `tokens/tokens.css`.
5. Run `pnpm test`. The contrast test stops a text colour with a contrast below 4.5:1 in a mode.
6. Run `pnpm run lint:tokens ../../src`. It finds each variable that has no token.
7. Run `make web-build` and open the `/design` page. Look at each component in the dark mode and in the light mode. The key `T` switches the mode.
8. Run `make web-pack-check`. It builds a small app from the packed file only.
9. Add the change to `CHANGELOG.md` and change the version. A new value is a minor version. A removed or renamed token is a major version.

## Change the UI

**Bottom line:** an agent changes the user interface (UI) with the `ds` command in one loop: find, shoot, change, shoot again, compare, check. Each step gives names, codes and numbers, and no page text. [cli/AGENTS.md](cli/AGENTS.md) tells the options and the exit codes of each subcommand.

1. Find the part. `make ds ARGS="list"` gives each component, layout and pattern with its page. `make ds ARGS="show <Name> --json"` gives the props, the fixtures and the folder. `make ds ARGS="usage <Name>"` gives each use on the site.
2. Start the work loop in a second terminal: `make ds-serve`. It builds the site again after each change. Before the next step, wait for the line `ds serve: build ok in N ms`. A failed build stops the loop.
3. Take the shots before the change. For each page, width and mode that the change can touch, run `make ds ARGS="shot <page> --width <375|768|1280> --mode <dark|light> --out <file>"`. `make ds` runs in `web/`, so make a folder outside the repo first. Then give an absolute path to `--out` and to `diff`.
4. Make the change with the smallest tool:
   - A token: `make ds ARGS="token get <path>"`, then `make ds ARGS="token set <path> <value>"`. The command writes `tokens/tokens.json` only after the token checks pass.
   - A fixture: `make ds ARGS="fixture add <Name> <fixture>"`, then change the new fixture in `X.fixtures.ts`.
   - The code of a component: change the files in its folder. Obey the rules above.
5. Take the shots after the change, with the same options and new file names.
6. Compare each pair: `make ds ARGS="diff <before> <after>"`. Read the share of changed pixels, not only the exit code. A page that you changed must show a share above 0. Each other page must show 0 changed pixels. Else the change is a regression, so go back to step 4.
7. Check the pages: `make ds ARGS="check <page>"` for the changed pages, then `make ds ARGS="check"` for all pages. The exit code must be 0. Fix each finding.
8. Update the stored accessible tree files of each changed design page, as [web/e2e/AGENTS.md](../../e2e/AGENTS.md) tells.
9. Add the change to `CHANGELOG.md` and change the version, as step 9 of "Apply a new design" tells. Then run `make check`. It must exit 0.
10. Push and open the pull request. A change to the look needs new visual baselines from Linux CI. Follow "Update the visual baselines" in [web/e2e/AGENTS.md](../../e2e/AGENTS.md).
