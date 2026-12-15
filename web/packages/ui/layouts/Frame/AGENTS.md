---
description: "Frame: The 3 columns of a page: the left sidebar, the main column and the right sidebar, with the theme."
tags: [agents, design]
timestamp: 2026-12-15T01:31:51Z
---

# Frame

**Bottom line:** The 3 columns of a page: the left slot, the main slot and the right slot. It loads the global theme and the loader of the theme panel. The loader reads the module `virtual:odere_ds/panel`, so a site that uses `Frame` must add the integration `odere_ds/workbench`.

## Why

Each page has the same frame. The app keeps the `html` element, the `head` and the Content Security Policy (CSP).

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `leftLabel` | `string` | Yes | The name of the left sidebar for a screen reader |
| `rightLabel` | `string` | Yes | The name of the right sidebar for a screen reader |
