---
description: "The presentation feature: the widget registry that maps each {{name}} line of a part page to a component."
tags: [agents, presentation]
timestamp: 2026-12-15T01:03:20Z
---

# web/src/features/presentation

**Bottom line:** `registry.ts` lists each widget name that a part page can use. `Nodes.astro` renders a part from its nodes, and `Widget.astro` puts the component of each widget in its place. A page that names an unknown widget stops the build.

## Why

The part pages in `web/src/content/parts/` keep their `{{name: arg}}` lines, so the text stays Markdown and `make lint-style` checks it. One registry keeps the names in one place.

## How

| File | What it holds |
|---|---|
| `registry.ts` | The widget names and `widgetOf`, which refuses an unknown name |
| `components.ts` | The component of each widget name. A widget with no component stops the build |
| `Nodes.astro` | Renders the nodes of `web/src/lib/nodes.ts` as HTML elements, with no `set:html`. A `pre` gets `tabindex="0"`, so the keyboard can scroll a wide code block |
| `Widget.astro` | Renders the component of one widget node, with its argument |
| `Nodes.test.ts` | Renders `Nodes.astro` with the Astro Container API: void elements, code blocks and escaped text |
| `registry.test.ts` | Each name of each part page is in the registry, and each registry name is on a page |

- **Add a widget:** add its name to `widgetNames`, then add its component to `widgetComponents`.
- **Check:** `npx vitest run src/features/presentation` in `web/`.
