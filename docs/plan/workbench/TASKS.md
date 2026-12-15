---
description: "The cards of the design system workbench of odere_ds: the pages, the browser gate, the theme panel and the ds command."
tags: [plan, docs, design]
timestamp: 2026-12-15T09:48:04Z
---

# Tasks: the design system workbench

**Bottom line:** the cards below build the workbench in 4 phases. Each card is one branch and one PR into the integration branch `w19-workbench`, with 300 production lines or less and the requirement ID R-S6. The plan PR `w19-workbench-plan` also goes into `w19-workbench`.

## Entry gate

| Item | Proof |
|---|---|
| W4 to W18 are merged into `w0-astro-plan` | `git log origin/w0-astro-plan` shows each card |
| PR #86 is merged to `main` with green CI | `gh pr view 86 --json state`; `gh pr checks 86` |
| `w19-workbench` starts from `main` after PR #86 | `git merge-base --is-ancestor 6ac28e4 origin/w19-workbench` |
| The gates pass on `w19-workbench` | `make check`; `make web-verify`; `make web-e2e`; `make web-pack-check` |

## Cards

| id | title | files | requirement | acceptance commands | status |
|---|---|---|---|---|---|
| W19 | Registry: `import.meta.glob` for the fixtures, the `Props` types and the `AGENTS.md` of the components and layouts, the completeness test in report mode, the `workbench.json` data. `catalogue.ts` stays until W20 | `web/packages/ui/workbench/registry.ts` | R-S6 | `make web-test`; `make web-build`; `make check` | open |
| W19b | Fixture backfill: a `default` and a `long` fixture for each component and layout. The completeness test becomes strict | `web/packages/ui/components/`, `web/packages/ui/layouts/` | R-S6 | `make web-test`; `make check` | open |
| W20 | Integration and pages: `odere_ds/workbench` with `injectRoute`, the index, the component pages, the pattern pages, `workbench.json`, the options `pages` and `panel`. Remove `web/src/catalogue/`, `design.astro` and `catalogue.ts` with each import of it. The full card had 350 production lines, so W20b has the rest | `web/packages/ui/workbench/`, `web/packages/ui/catalogue.ts`, `web/packages/ui/catalogue.test.ts`, `web/packages/ui/index.ts`, `web/src/catalogue/`, `web/src/pages/design.astro`, `web/packages/ui/package.json`, `web/astro.config.mjs` | R-S6 | `make web-build`; `make web-verify`; `make web-e2e`; `make check` | open |
| W20b | The isolated fixture pages: `pages/fixture.astro` and its route. The pack check builds `/design/` from the packed file | `web/packages/ui/workbench/`, `web/pack-fixture/`, `scripts/web_pack_check.sh` | R-S6 | `make web-build`; `make web-verify`; `make web-pack-check`; `make web-e2e`; `make check` | open |
| W21 | Workbench browser gate: one Playwright test file over `workbench.json`. For each page in both modes: axe with no violation, no CSP violation, the accessible tree file compared with the stored file | `web/e2e/workbench.test.ts`, `web/e2e/aria/` | R-S6 | `make web-e2e`; `make check` | open |
| W22 | Colour: each colour token in each mode as a swatch, the contrast pairs with PASS or FAIL at 4.5:1 from `tokens/contrast.ts`, the `swatches.css` endpoint with classes only | `web/packages/ui/workbench/foundations/` | R-S6 | `make web-test`; `make web-verify`; `make web-e2e`; `make check` | open |
| W22b | Type, space, radius, screens, the two modes side by side, print | `web/packages/ui/workbench/foundations/` | R-S6 | `make web-test`; `make web-verify`; `make web-e2e`; `make check` | open |
| W23 | How a component works, part 1: the `Props` reader with the TypeScript compiler API and the state groups | `web/packages/ui/workbench/component/` | R-S6 | `make web-test`; `make web-verify`; `make web-e2e`; `make check` | open |
| W23b | How a component works, part 2: the behaviour row, the keyboard table, the use-on-site scan of `web/src/` | `web/packages/ui/workbench/component/` | R-S6 | `make web-test`; `make web-verify`; `make web-e2e`; `make check` | open |
| W24 | Guideline text: principles, accessibility, text style (STE), layout, motion, data display | `web/packages/ui/docs/` | R-S6 | `make docs`; `make lint-style`; `make check` | open |
| W24b | Guideline pages, the `/design/site/` page with a link to each site page, the changes page from `web/packages/ui/CHANGELOG.md` | `web/packages/ui/workbench/guidelines/` | R-S6 | `make web-verify`; `make web-e2e`; `make check` | open |
| W25 | Visual baselines in both modes: each design page and each site page at 1280 px, each fixture page also at 375 and 768 px, the hover and focus states of each interactive component, the print view. Made and compared on Linux CI only, with a diff of 1% or less | `web/e2e/workbench-visual.test.ts`, `web/e2e/__snapshots__/`, `.github/workflows/ci.yml` | R-S6 | `make web-e2e`; `make check` | open |
| W26 | `ds serve`, part 1: build, serve `dist/` on `127.0.0.1` with `node:http`, watch with `fs.watch`, build again, the event endpoint, `make ds-serve`. The PR body gives the build time | `web/packages/ui/cli/serve.ts`, `Makefile` | R-S6 | `make web-test`; `make ds-serve ARGS="--once"`; `make check` | open |
| W26b | `ds serve`, part 2: the save endpoint with the same-origin check, a JSON body only, and the token build, lint and contrast check before the write of `tokens/tokens.json` | `web/packages/ui/cli/save.ts`, `web/packages/ui/cli/serve.ts` | R-S6 | `make web-test`; `make ds-serve ARGS="--once"`; `make check` | open |
| W27 | Theme panel, part 1: the loader (key `D`, `#design`), the panel module with a dynamic `import()`, nodes with `createElement` and `textContent` only, the live change with the CSS Object Model | `web/packages/ui/workbench/theme-panel/`, `web/packages/ui/behaviours/theme-panel.ts` | R-S6 | `make web-test`; `make web-verify`; `make web-e2e`; `make check` | open |
| W27b | Theme panel, part 2: save to `ds serve` or a `Blob` download, a new load on the build event | `web/packages/ui/workbench/theme-panel/` | R-S6 | `make web-test`; `make web-verify`; `make web-e2e`; `make check` | open |
| W28 | `ds` command, part 1: `list`, `show`, `usage`, the JSON output, the `bin` entry, `make ds` | `web/packages/ui/cli/`, `Makefile` | R-S6 | `make web-test`; `make ds ARGS="list"`; `make check` | open |
| W28b | `ds` command, part 1b: `token get`, `token set` with the token checks, `fixture add` with `astro check` | `web/packages/ui/cli/` | R-S6 | `make web-test`; `make check` | open |
| W29 | `ds` command, part 2: `shot` and `diff` on `ds serve`, with Playwright | `web/packages/ui/cli/` | R-S6 | `make web-test`; `make check` | open |
| W29b | `ds` command, part 3: `check` on `ds serve`, and the shared browser checks of `web/e2e/` in `cli/probe.ts` | `web/packages/ui/cli/`, `web/e2e/` | R-S6 | `make web-test`; `make ds ARGS="check"`; `make check` | open |
| W30a | Stylelint rules for `web/src/` in the Stylelint config that exists, strict from the start (red line RL-3) | `web/.stylelintrc.json`, `web/src/TODO.md` | R-S6 | `make web-lint`; `make check` | open |
| W30b | The procedure "Change the UI" in the package `AGENTS.md` and the skill file `.claude/skills/ui-change/SKILL.md` | `web/packages/ui/AGENTS.md`, `.claude/skills/ui-change/` | R-S6 | `make lint-style`; `make docs`; `make check` | open |
| W31 | pnpm in place of npm: `pnpm-lock.yaml`, `pnpm-workspace.yaml` with the install rules, `.npmrc`, `packageManager`, the pnpm setup in CI, `pnpm audit`. No hidden dependency: each package declares each import, and `odere_ds` declares its peer dependencies | `web/package.json`, `web/pnpm-workspace.yaml`, `web/packages/ui/package.json`, `Makefile`, `scripts/web_pack_check.sh`, `.github/workflows/` | R-S6 | `make web-verify`; `make web-e2e`; `make web-pack-check`; `make check` | open |

## Order

- **Phase A, the base and the gate:** W19, W19b, W20, W20b, W21, in this order.
- **Phase B, see:** W22, W22b, W23, W23b, W24b, then W25. W24 runs in the docs lane beside W22 to W23b.
- **Phase C, correct:** W26, W26b, W27, then W27b.
- **Phase D, agent interface:** W28, W28b, W29, W29b, W30a, then W30b.
- **Tools:** W31 runs after W30b. It changes no page.

One code card runs at a time, because many cards touch `web/packages/ui/workbench/` and `index.ts`.

## Rules for each card

- Write the failing test first. The PR body names it.
- Tests use a fixed clock, a fixed seed and no network. The `ds serve` tests use a temp copy of the package.
- From W21 on, each new page is in `workbench.json`, so `make web-e2e` checks it.
- From W25 on, a visual change needs a new baseline from Linux CI and a note from the reviewer.
- Quote `gh pr checks <n>` before the card is ready. A pass on macOS is not enough.
- A problem outside the card goes to the `TODO.md` of its folder, with its evidence.

The design of each card is in architecture decision record (ADR) [0026](../../adr/0026-design-system-workbench.md).
