---
description: "Button: A button that does not submit a form, with a plain look or a chip look and a pressed state."
tags: [agents, design]
timestamp: 2026-12-15T01:20:51Z
---

# Button

**Bottom line:** A button with the text of the label prop. It never submits a form.

## Why

The Copy button and the filter chips share one component, so they have the same focus ring and the same states.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `label` | `string` | Yes | The text of the button |
| `variant` | `"plain" \| "chip"` | No | The look. The default is `plain` |
| `pressed` | `boolean` | No | Sets `aria-pressed`. Use it for a toggle |
| `value` | `string` | No | Sets `data-value`, for a behaviour that reads the value |
