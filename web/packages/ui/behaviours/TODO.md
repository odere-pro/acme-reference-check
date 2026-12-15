---
description: "Open items of the behaviours of odere_ds."
tags: [todo, design]
timestamp: 2026-12-15T15:40:00Z
---

# TODO: behaviours

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Keep the bars and the measured label of a bar chart inside the chart when the sum of the steps or the measured value is more than the target | `stackLayout` in `charts.ts` sets the scale from the target only (`SPAN / (target * 1.1)`). With `target: 4` and `measured: 5.25` in a `BarChart` fixture, the bars and the label "5.25 s" go past the right edge of the SVG and the chart clips them. The `long` fixture keeps the target at 6 until this item is done | owner |
