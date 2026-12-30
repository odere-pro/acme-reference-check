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
| Remove the `px` widths of `layouts/site-frame.css`, `features/architecture/diagram-colours.css`, `features/data-review/Review.astro` and `pages/index.astro` | A container query and a media query cannot use `var()`. The exceptions allow `px` only in the condition of a query | developer |
| Remove the glass rules of the narrow bar in `layouts/site-frame.css` | `ui-components-kit` 1.0.0 makes the bar solid while a part of it has `aria-expanded="true"`. The closed SearchDialog in the bar always has such a field, so the glass of the kit never shows. The correction belongs in the kit | owner |
