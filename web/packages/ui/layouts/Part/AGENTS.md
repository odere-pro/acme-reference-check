---
description: "Part: One part of the page: a kicker, a heading, a lead and the content, with the part number for the scroll tracking."
tags: [agents, design]
timestamp: 2026-12-15T01:31:51Z
---

# Part

**Bottom line:** One part of the page, with a kicker, a heading, an optional lead and the slot.

## Why

Each part has the same head and the same space. The scroll tracking finds the part with its number.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `id` | `string` | Yes | The ID of the part, for the links |
| `number` | `string` | Yes | The number of the part, for the scroll tracking |
| `kicker` | `string` | Yes | The short label above the heading |
| `title` | `string` | Yes | The heading |
| `lead` | `string` | No | The opening sentence |
