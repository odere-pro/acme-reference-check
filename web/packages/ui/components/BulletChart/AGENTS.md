---
description: "BulletChart: One bullet bar for each signal: a track, a value bar and a dashed target mark, with a legend."
tags: [agents, design]
timestamp: 2026-12-15T01:24:21Z
---

# BulletChart

**Bottom line:** One row for each signal, with a track, a value bar and a dashed target mark, as inline scalable vector graphics (SVG).

## Why

The reader compares each value with its target on its own scale. The maths is in `behaviours/charts.ts`.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `title` | `string` | Yes | The name of the chart for a screen reader |
| `rows` | `{ label; value; target; unit }[]` | Yes | One row for each signal |
| `texts` | `object` | Yes | The labels: `scale`, `value`, `valueKey` and `targetKey` |
