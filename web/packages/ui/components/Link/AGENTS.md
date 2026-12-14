---
description: "Link: A link with a default look or a quiet look, a current page mark and a safe external mode."
tags: [agents, design]
timestamp: 2026-12-15T01:18:45Z
---

# Link

**Bottom line:** A link with the text of the label prop. The quiet look is for lists of links, for example a sidebar.

## Why

One component gives each link the same look, the same current mark and the same safe attributes.

## How

| Prop | Type | Required | What it is |
|---|---|---|---|
| `href` | `string` | Yes | The address |
| `label` | `string` | Yes | The text of the link |
| `variant` | `"default" \| "quiet"` | No | The quiet look has the muted colour and no line under the text |
| `current` | `boolean` | No | Sets `aria-current="page"`. The quiet look then has the text colour and the medium weight |
| `external` | `boolean` | No | Opens the link in a new tab, with `target="_blank"` and `rel="noopener"` |
