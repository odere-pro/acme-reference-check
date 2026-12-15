---
description: "ModeSwitch: the button that switches between the dark mode and the light mode, also with one key."
tags: [agents, design]
timestamp: 2026-12-15T01:06:10Z
---

# ModeSwitch

**Bottom line:** a button that switches the mode of the page. The key `T` also switches the mode. The page stores the choice.

## Why

The reader can choose the mode. The first visit follows the system mode.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `dark` | `string` | Yes | The text in the dark mode |
| `light` | `string` | Yes | The text in the light mode |
| `toDark` | `string` | Yes | The action for a screen reader in the light mode. The label is the shown text, a colon and this action |
| `toLight` | `string` | Yes | The action for a screen reader in the dark mode. The label is the shown text, a colon and this action |
| `shortcut` | `string` | No | The key that switches the mode. The default is `t` |

- **Behaviour:** `behaviours/mode.ts`. The key works only without a modifier key and outside a text field.
- **Server label:** the built button shows the dark text and label. `mode.ts` sets the text and the label of the current mode when it runs. The button needs JavaScript (JS) to work.
- **Before the first paint:** the page sets `data-theme` from the stored key `theme`. Else the page shows the dark mode for a short time.
