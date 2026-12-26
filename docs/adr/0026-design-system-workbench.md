---
description: "Build the design system workbench into the package odere_ds, with one build and the strict Content Security Policy (CSP)."
tags: [adr, docs, design]
timestamp: 2026-12-15T09:48:04Z
---

# ADR 0026: the design system workbench in odere_ds

**Bottom line:** the package `odere_ds` will have a workbench, `odere_ds/workbench`. It shows the foundations, the theme, the components and how they work, the patterns, the guidelines and the site pages. A theme panel changes the tokens on the real site pages. The `ds` command gives agents the same functions. The work loop and GitHub Pages use the same build with the same Content Security Policy (CSP).

| Field | Value |
|---|---|
| Status | Superseded by [ADR 0027](0027-site-uses-ui-components-kit.md) |
| Date | 2026-12-15 |
| Requirement | R-S6 |
| Source | `docs/adr/0025-astro-site-and-design-system.md`, `web/packages/ui/catalogue.ts`, `web/src/catalogue/Catalogue.astro` |

## Context

Architecture decision record (ADR) 0025 made the package `odere_ds` and a `/design` page that shows the fixtures of each component. The owner wants more than this page:

- See the full design system: the foundations, the theme and the components with their states and their behaviour.
- See the patterns, the guidelines and the site pages.
- Correct the look, and see the change on the real site pages.
- Give agents one interface for each change to the user interface (UI) and the user experience (UX).

The components are `.astro` files. They render only on the server, at build time. Each built page has the strict CSP of ADR 0025, with `default-src 'none'`, `form-action 'none'` and no `frame-src`. The owner wants the work loop and the build to be the same, and wants the design pages on GitHub Pages.

## Options

1. **Storybook 10 with the community framework `@storybook-astro/framework`.** It renders `.astro` files through the Astro Container. It is not official Storybook. Its controls are off in a static build.

   Its interface has inline scripts and styles, so it cannot pass the CSP check. Telemetry is on by default. Each component needs a second file, `X.stories.ts`. It does not show the tokens or the site pages.
2. **Histoire or Ladle.** Histoire supports Vue, React and Svelte. Ladle supports React only. Neither can show an `.astro` component.
3. **Astrobook.** An Astro integration with a subset of Component Story Format (CSF) 3. One maintainer, a version before 1.0, Astro 7 support not stated, and the CSP of its interface not known.
4. **A workbench in the package, built with Astro.** It reads the package files. It holds no copy of a token, a fixture or a prop.

## Decision

Option 4. The workbench obeys these rules:

- **Package part:** the workbench is an Astro integration that the package exports, `odere_ds/workbench`. It adds its pages with `injectRoute` at a base path that the site chooses. It moves with the package to its own repo.
- **Sources:** `tokens/tokens.json` for the theme, `X.fixtures.ts` for the examples, `X.types.ts` for the props, the `AGENTS.md` files and `docs/*.md` of the package for the text. The workbench finds them with `import.meta.glob`.
- **Pages:** the index, the foundations, one page for each component and one isolated page for each fixture. Also the patterns, the guidelines, the site pages, the changes, and `workbench.json` for tools.
- **Foundations:** colour with contrast, type, space, radius, screens, modes and print.
- **One build:** the work loop uses `ds serve`. It builds the site, serves `web/dist/` on `127.0.0.1` with the same CSP, and builds again after a change. The work loop does not use `astro dev`, because Vite injects inline styles and scripts in dev.
- **Theme panel:** a loader on each page opens the panel with the key `D` or the address part `#design`. The panel loads with a dynamic `import()`. It changes a `--ui-` variable with the CSS Object Model. On `ds serve` it saves to `tokens/tokens.json` after the token build, the token lint and the contrast check. On GitHub Pages it gives the file as a download.
- **Props:** no live props panel, because a static page cannot render an `.astro` component again. A new fixture and a new build show new props.
- **Agent interface:** the `ds` command (`serve`, `list`, `show`, `token get`, `token set`, `usage`, `fixture add`, `shot`, `diff`, `check`) and the procedure "Change the UI" in the package `AGENTS.md`.
- **Public pages:** the design pages and the panel loader ship on GitHub Pages. The options `pages: false` and `panel: false` remove them from the build of another site.

## Consequences

- The `/design` page of ADR 0025 and `catalogue.ts` go away. The workbench replaces them.
- The work loop is slower than the hot reload of `astro dev`. The owner accepts this.
- The CSP of ADR 0025 does not change.
- Each component needs a `default` and a `long` fixture.
- `ds serve` writes files in the repo. It accepts only a same-origin JSON request and writes only `tokens/tokens.json`.
- A site page cannot set its own colour or size. The look comes only from the package.
- The site that uses `odere_ds` installs `typescript`. Card W31 changed `typescript` from a runtime dependency to a peer dependency of the package. The props reader uses the TypeScript compiler API in the build of the site. The owner chose this over a generated data file.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The workbench holds no copy of a source | The registry test in `make web-test` | A component folder has no `Props`, no `default` fixture or no `long` fixture, or the registry misses a folder |
| Each design page is accessible and obeys the CSP | The workbench test file in `make web-e2e` | axe finds a violation, or the browser reports a CSP violation, on a page of `workbench.json` in a mode |
| The workbench moves with the package | `make web-pack-check` | The fixture app cannot build `/design/` from the packed file |
| `ds serve` writes only checked tokens | The `ds serve` tests in `make web-test` | A request from another origin, a bad body or a failed check changes a file |
| The look comes only from the package | Stylelint for `web/src/` in `make web-lint`, strict from card W30a. Each exception is in `web/src/TODO.md` | A file in `web/src/` has a hex colour, a named colour, a colour function or a unit other than `%`, `fr`, `s` and `ms` |
| The look does not change by accident | The visual test file in `make web-e2e` on Linux CI | A screenshot differs by more than 1% from its baseline |
