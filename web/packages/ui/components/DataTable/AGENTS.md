---
description: "DataTable: A table that the build makes from comma separated text, with badges and the tags of each row."
tags: [agents, design]
timestamp: 2026-12-15T01:26:26Z
---

# DataTable

**Bottom line:** A table that the build makes from comma separated values (CSV). A known value shows as a badge. Each row gets the tags for a filter.

## Why

The page needs no script to show a table, and a filter bar can find the tags of each row.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `csv` | `string` | Yes | The comma separated values (CSV), with a head row |
| `id` | `string` | No | The ID of the table. A filter bar finds the table with it |
| `caption` | `string` | No | The title of the table |
| `badges` | `Record<string, Tone>` | No | The cell values that show as a badge, with the tone of each |
| `tagColumns` | `string[]` | No | The columns that give the tags of each row |
