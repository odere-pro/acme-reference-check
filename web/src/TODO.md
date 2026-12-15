---
description: "Open items of the site code: the values that the Stylelint gate of RL-3 still lets through."
tags: [todo, design]
timestamp: 2026-12-15T18:08:09Z
---

# TODO: src

**Bottom line:** 3 open items. Remove an item when it is done.

Each item is one exception in an `overrides` entry of `web/.stylelintrc.json`. Remove the exception with the item when the package gives the value.

| Item | Why it is open | Who decides |
|---|---|---|
| Move the 3 `color-mix` tints of `features/architecture/Diagram.astro` to tokens | The diagram fills mix `--ui-color-series-2`, `--ui-color-pass` and `--ui-color-fail` with `--ui-color-surface` at `--ui-mix-tint`. `odere_ds` has no token for a tinted colour, and this card does not change `web/packages/ui/` | developer |
| Move the 2 `color-mix` cell colours of `features/presentation/Prose.astro` to tokens | The `td.good` and `td.bad` cells mix `--ui-color-pass` and `--ui-color-fail` with `transparent` at `--ui-mix-cell`. `odere_ds` has no token for a cell colour | developer |
| Remove the `767px` breakpoint of `features/data-review/Review.astro` | A media query cannot use `var()`. The package also writes `767px` in each media query. The exception allows `px` only as the value `767px` of a `width` media feature | developer |
