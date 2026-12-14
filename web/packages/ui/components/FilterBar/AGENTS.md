---
description: "FilterBar: A group of chips that filter the rows of a table by tag, with a live count."
tags: [agents, design]
timestamp: 2026-12-15T01:26:26Z
---

# FilterBar

**Bottom line:** A group of chips that filter the rows of one table by tag. A count says how many rows show.

## Why

The reader can find the rows of one state fast. The count is live, so a screen reader reads the change.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `target` | `string` | Yes | The ID of the table |
| `label` | `string` | Yes | The name of the group |
| `count` | `string` | Yes | The count text. `{shown}` and `{total}` become numbers |
| `filters` | `{ value: string; label: string }[]` | Yes | The chips. The first chip shows all rows, so give it the value `""` |
