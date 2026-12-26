---
description: "Open items of the site code: the values that the Stylelint gate of RL-3 still lets through."
tags: [todo, design]
timestamp: 2026-12-15T18:08:09Z
---

# TODO: src

**Bottom line:** 4 open items. Remove an item when it is done.

Each item is one exception in an `overrides` entry of `web/.stylelintrc.json`. Remove the exception with the item when the package gives the value.

| Item | Why it is open | Who decides |
|---|---|---|
| Replace the tints of `features/architecture/Diagram.astro` with colours | The diagram fills mix `--diagram-` colours with `color-mix`. The result is the same as on the old site | developer |
| Move the colours of `features/architecture/diagram-colours.css` to the package | `ui-components-kit` has no component that changes the colours of a diagram with the mode. The file holds hex colours, and the gate allows only `--diagram-` properties in it | owner |
| Remove the `px` widths of `layouts/site-frame.css`, `layouts/side-columns.css`, `features/architecture/diagram-colours.css` and `features/data-review/Review.astro` | A container query and a media query cannot use `var()`. The exceptions allow `px` only in the condition of a query | developer |
| Remove `layouts/SideColumns.astro`, its files and the rule of the current part in `layouts/site-frame.css` | `ui-components-kit` 0.5.0 has no narrow, movable or closed side column, and it draws a line at the current part. The owner asked for the same change in the package | owner |
