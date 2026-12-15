---
description: "PartNav: The list of the parts as links, with a counter. The part in view shows bright."
tags: [agents, design]
timestamp: 2026-12-15T01:29:20Z
---

# PartNav

**Bottom line:** A named navigation with one link for each part, and a counter of the part in view. Its script starts the scroll tracking.

## Why

The reader sees the full page and the part in view. The scroll tracking updates the links, the section lists, the counter and the address.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `label` | `string` | Yes | The name of the navigation |
| `counter` | `string` | Yes | The counter text. `{part}` and `{total}` become numbers. The page shows part 1 before the script runs |
| `parts` | `{ id: string; number: string; label: string }[]` | Yes | The ID, the number and the full link text of each part |
| slot | HTML | No | The content between the list and the counter, for example a `ProgressBar` |
