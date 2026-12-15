---
description: "Open items of the design system workbench."
tags: [todo, design]
timestamp: 2026-12-15T14:20:00Z
---

# TODO: workbench

**Bottom line:** 4 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Show the slot of a component on its page | The `CopyButton` page shows the button with no code block, so Copy has nothing to copy there. The `CodeCopy` pattern shows it with a code block. A fixture has props only and cannot give the slot | owner |
| Run the pack check in CI | `make web-pack-check` is the only check that `/design/` builds from the packed file. It is not in `make check` and not in `.github/workflows/ci.yml`, so a broken package file list can merge | owner |
| Resolve an alias in a contrast pair | `modeColours` of `tokens/contrast.ts` gives the raw value of a colour token. A value such as `{color.x}` gives no ratio, and the pair shows FAIL with `n/a` on the colour page. No colour token of a mode is an alias now | owner |
| Check the colour contrast that axe cannot measure | On the pages of `BarChart`, `BulletChart`, `PartNav`, the `long` fixture of `Badge` and the `long` fixture of `Part`, axe gives `color-contrast` as incomplete, not as a pass. The SVG text of a chart and text over other elements have no background that axe can read. `e2e/workbench.test.ts` fails only on a violation | owner |
