---
description: "Figure: An image or an inline drawing with an optional caption."
tags: [agents, design]
timestamp: 2026-12-15T01:20:51Z
---

# Figure

**Bottom line:** An image from the src prop, or the drawing in the slot, with an optional caption.

## Why

Each diagram and each chart has the same space around it and the same caption.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `alt` | `string` | Yes | The text of the image for a screen reader |
| `src` | `string` | No | The address of the image. Without it, the figure shows the slot |
| `caption` | `string` | No | The text below the figure |
