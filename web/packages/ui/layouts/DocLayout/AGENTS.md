---
description: "DocLayout: The frame of one document page: the navigation on the left and one article in the main column."
tags: [agents, design]
timestamp: 2026-12-15T01:31:51Z
---

# DocLayout

**Bottom line:** The frame of one document page, with the navigation in the left slot and one article in the main column.

## Why

Each document page has the same frame as the main page.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `title` | `string` | Yes | The heading of the document |
| `leftLabel` | `string` | Yes | The name of the left sidebar |
| `rightLabel` | `string` | Yes | The name of the right sidebar |
| `kicker` | `string` | No | The short label above the heading |
