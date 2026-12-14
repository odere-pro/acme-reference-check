---
description: "CopyButton: A copy button over the code block of the slot, with a done text and a failed text."
tags: [agents, design]
timestamp: 2026-12-15T01:26:26Z
---

# CopyButton

**Bottom line:** A button that copies the text of the code block in the slot.

## Why

The reader can copy a command with one click. If the browser refuses, the button tells the reader to select the text.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `label` | `string` | Yes | The text of the button |
| `done` | `string` | Yes | The text after a copy |
| `failed` | `string` | Yes | The text when the copy fails |
