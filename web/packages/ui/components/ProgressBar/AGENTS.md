---
description: "ProgressBar: A native progress element with the dotted look, a label and a value text."
tags: [agents, design]
timestamp: 2026-12-15T01:20:51Z
---

# ProgressBar

**Bottom line:** A native `progress` element with the dotted look of the site and a value text next to it.

## Why

A screen reader reads the value of a native element. The value text is hidden from a screen reader, so the reader does not hear each scroll step. A behaviour sets the `value` property, so the page needs no `style` attribute.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `value` | `number` | Yes | The value. The component keeps it between 0 and `max` |
| `label` | `string` | Yes | The label for a screen reader |
| `text` | `string` | Yes | The value text next to the bar, for example a percent |
| `max` | `number` | No | The maximum. The default is 100 |
| `template` | `string` | No | The value text while the reader scrolls. `{percent}` becomes the number. With it, the bar follows the scroll of the page. Without it, the bar keeps its value |
