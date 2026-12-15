---
description: "Toc: The list of the sections of one part, as links. The section in view shows bright."
tags: [agents, design]
timestamp: 2026-12-15T01:29:20Z
---

# Toc

**Bottom line:** A named navigation with the links to the sections of one part. The section in view shows bright.

## Why

The reader sees where they are in a part and can go to a section with one click.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `part` | `string` | Yes | The number of the part. The scroll tracking shows only the list of the part in view |
| `label` | `string` | Yes | The name of the navigation |
| `items` | `{ id: string; label: string }[]` | Yes | The ID and the text of each section |
