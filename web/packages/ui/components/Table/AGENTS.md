---
description: "Table: A data table from a head row and rows of text, with a caption and right-aligned number columns."
tags: [agents, design]
timestamp: 2026-12-15T01:20:51Z
---

# Table

**Bottom line:** A table from the head and rows props. The head stays at the top when the reader scrolls.

## Why

Each table of the site has the same look and the same structure for a screen reader.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `head` | `string[]` | Yes | The names of the columns |
| `rows` | `string[][]` | Yes | The cells of each row |
| `caption` | `string` | No | The title of the table |
| `numeric` | `number[]` | No | The indexes of the number columns. These columns align to the right |
