---
description: "Frame: The 3 columns of a page: the left sidebar, the main column and the right sidebar, with the theme."
tags: [agents, design]
timestamp: 2026-12-15T01:31:51Z
---

# Frame

**Bottom line:** The 3 columns of a page: the left slot, the main slot and the right slot. It loads the global theme.

## Why

Each page has the same frame. The app keeps the `html` element, the `head` and the Content Security Policy (CSP).

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `leftLabel` | `string` | Yes | The name of the left sidebar for a screen reader |
| `rightLabel` | `string` | Yes | The name of the right sidebar for a screen reader |
