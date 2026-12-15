---
description: "VisuallyHidden: Text for a screen reader only, hidden from view."
tags: [agents, design]
timestamp: 2026-12-15T01:18:45Z
---

# VisuallyHidden

**Bottom line:** Text that a screen reader reads but that the page does not show.

## Why

Some controls need more words for a screen reader than the page shows, for example a link that opens a new tab.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `text` | `string` | Yes | The text for the screen reader |
