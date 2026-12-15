---
description: "StatTiles: Large value tiles, each with a name, a value, a detail and a base line."
tags: [agents, design]
timestamp: 2026-12-15T01:24:21Z
---

# StatTiles

**Bottom line:** A grid of tiles. Each tile has a name, a large value, a detail and a base line.

## Why

The reader sees the main numbers first. The app formats each value, for example with `percent` from the package.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `tiles` | `Tile[]` | Yes | Each tile: `name`, `value`, `detail` and `base`, all text |
