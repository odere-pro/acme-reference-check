---
description: "The layouts of the package: the page frame, the parts, the sections and the document page."
tags: [agents, design]
timestamp: 2026-12-15T01:31:51Z
---

# layouts

**Bottom line:** each layout has one folder with the same 5 files as a component. A layout puts the slots of a page in place.

## Why

The frame, the parts and the sections have the same space on each page. The scroll tracking finds the parts and the sections by their data attributes.

## How

| Layout | What it does |
|---|---|
| [Frame](Frame/AGENTS.md) | The 3 columns of a page. It loads the global theme |
| [Part](Part/AGENTS.md) | One part with a kicker, a heading and a lead |
| [Section](Section/AGENTS.md) | One section of a part |
| [DocLayout](DocLayout/AGENTS.md) | The frame of one document page |

## Rules

- **Slots:** a layout styles the content of a slot only with `:global()` inside its own class.
- **Document:** the app writes the `html` element, the `head` and the Content Security Policy (CSP). A layout writes only the `body` content.
