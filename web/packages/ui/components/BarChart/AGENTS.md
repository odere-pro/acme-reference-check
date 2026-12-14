---
description: "BarChart: A stacked bar of step budgets against a target line, with a measured bar and a legend."
tags: [agents, design]
timestamp: 2026-12-15T01:24:21Z
---

# BarChart

**Bottom line:** an inline scalable vector graphics (SVG) chart. It shows the step budgets, the measured value and a dashed target line.

## Why

The reader compares the sum of the steps and the measured value with the target. The maths is in `behaviours/charts.ts`.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `title` | `string` | Yes | The name of the chart for a screen reader |
| `steps` | `{ label: string; value: number }[]` | Yes | The budget of each step |
| `target` | `number` | Yes | The target |
| `measured` | `number` | Yes | The measured value |
| `unit` | `string` | Yes | The unit after each number |
| `texts` | `object` | Yes | The labels: `budget`, `measured`, `target` and `measuredKey` |
