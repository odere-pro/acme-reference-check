---
description: "Badge: A short state label, for example a test result, in the colour of its tone."
tags: [agents, design]
timestamp: 2026-12-15T01:18:45Z
---

# Badge

**Bottom line:** A short label in the colour of its state. The text comes from the label prop.

## Why

The reader sees the state of a row at a glance. The colour is not the only sign, because the label also says the state.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `label` | `string` | Yes | The text of the badge |
| `tone` | `"pass" \| "fail" \| "warn" \| "neutral"` | No | The colour of the state. The default is `neutral` |
