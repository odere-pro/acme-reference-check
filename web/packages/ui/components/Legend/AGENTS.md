---
description: "Legend: The keys of a chart: one colour square and one label for each series."
tags: [agents, design]
timestamp: 2026-12-15T01:24:21Z
---

# Legend

**Bottom line:** One colour key and one label for each series of a chart.

## Why

The colour of a chart is not the only sign of a series. The legend gives each colour its name.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `items` | `{ key: Key; label: string }[]` | Yes | The keys. `Key` is `s1` to `s6`, `done` or `target` |
