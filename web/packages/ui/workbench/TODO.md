---
description: "Open items of the design system workbench."
tags: [todo, design]
timestamp: 2026-12-15T14:20:00Z
---

# TODO: workbench

**Bottom line:** 5 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Show the slot of a component on its page | The `CopyButton` page shows the button with no code block, so Copy has nothing to copy there. The `CodeCopy` pattern shows it with a code block. A fixture has props only and cannot give the slot | owner |
| Run the pack check in CI | `make web-pack-check` is the only check that `/design/` builds from the packed file. It is not in `make check` and not in `.github/workflows/ci.yml`, so a broken package file list can merge | owner |
| Decide the `h1` and the `main` of an isolated fixture page | A fixture page has no `h1`, and a layout fixture other than `Frame` has no `main` element. The WCAG 2.2 AA tags of `e2e/a11y.test.ts` pass, but the axe best-practice rules can report them. Card W21 runs axe on each page | W21 |
| Resolve an alias in a contrast pair | `modeColours` of `tokens/contrast.ts` gives the raw value of a colour token. A value such as `{color.x}` gives no ratio, and the pair shows FAIL with `n/a` on the colour page. No colour token of a mode is an alias now | owner |
| Use one scan for the use of a component on the site | `ds usage` in `cli/ds.ts` has its own scan of `web/src/`: a line with the tag or with an import from `odere_ds`. Card W23b adds the scan of the component pages. Two scans can give different results. When the function of W23b is on `w19-workbench`, `ds usage` must use it, and its own scan goes away | W23b |
