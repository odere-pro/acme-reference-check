---
description: "The changes of each version of the design system package."
tags: [changelog, design]
timestamp: 2026-12-15T00:57:51Z
---

# Changelog

**Bottom line:** each version of `odere_ds` follows semantic versioning (semver). A removed or renamed token, prop or export is a major version.

## Unreleased

- Add the design tokens in `tokens/tokens.json`: the dark mode, the light mode, print, the golden ratio type scale, the spacing, the widths and the breakpoints.
- Add the build to `tokens.css` with the `--ui-` prefix, and the token lint.
- Add the theme: the local fonts, the base styles, the type, the code classes and the print style.
- Add the `mode.ts` behaviour and the `ModeSwitch` component.
- Add the primitives `Badge`, `Figure`, `Kicker`, `Lead`, `Link` and `VisuallyHidden`.
- Add the primitives `Button`, `ProgressBar` and `Table`, with the `progress.ts` behaviour.
- Add the chart maths `charts.ts` and the `StatTiles` and `Legend` components.
- Add the `BarChart` and `BulletChart` components.
- Add `DataTable` and `CopyButton`, with the `csv-table.ts` and `copy.ts` behaviours.
- Add `FilterBar`, with the `filters.ts` behaviour.
- Add the layouts `Frame`, `Part`, `Section` and `DocLayout`.
- Add `Toc` and `PartNav`, with the `scrollspy.ts` behaviour.
- Give `Table` and `DataTable` a `tabindex` of 0, so the keyboard can scroll a wide table (axe rule `scrollable-region-focusable`).
- Add the `catalogue` export, the procedure to apply a new design, and the `astro` peer dependency.
- The label of `ModeSwitch` starts with its shown text, as Web Content Accessibility Guidelines (WCAG) 2.5.3 requires. A catalogue entry can give a `sample` for the slot.
- Add the workbench registry: the `registry`, `gaps` and `workbench` exports and the `workbench.json` data.
- Add the Astro integration `odere_ds/workbench`, with the options `base`, `pages`, `panel` and `csp`. It adds the index page, one page for each component and layout, the pattern pages and `workbench.json`.
- Add one isolated page for each fixture, at `components/<name>/<fixture>/` and `layouts/<name>/<fixture>/`.
- Remove the `catalogue` export and the temporary `workbenchFile` export. The workbench pages replace the `/design` page of a site.
- Add the props table and the state groups to each component page and layout page. Add `typescript` 6.0.3 as a dependency, because the props reader runs in the build of the site.
- Add the workbench pages `guidelines/<name>/`, `site/` and `changes/`. The package ships `docs/`.
- Add the behaviour row, the keyboard table and the use on the site to each component page and layout page. The behaviours `copy.ts`, `filters.ts` and `mode.ts` export `keyboard`, and `mode.ts` exports `SHORTCUT`.
- Add the foundation pages: colour with the contrast pairs, type, space, radius, screens, modes and print.
- Add the `ds serve` work loop: one build, a static server on `127.0.0.1`, a new build after a change, and the build events. The save route writes `tokens/tokens.json` only after the token checks pass.
- Add the theme panel: the key `D` or the address part `#design` opens it, and it changes a `--ui-` variable live on the page.
- Add the `ds` command, the `bin` entry `ds`: `list`, `show`, `usage`, `token get`, `token set`, `fixture add`, `shot`, `diff` and `check`.
- Add the save of the theme panel. Through `ds serve` it writes `tokens/tokens.json` and loads the page again after a good build. On a static host it gives `tokens.json` as a download.
