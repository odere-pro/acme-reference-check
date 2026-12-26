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
| `Nodes.astro` | Renders the nodes of `web/src/lib/nodes.ts` as HTML elements, with no `set:html`. A `pre` gets `tabindex="0"`, so the keyboard can scroll a wide code block. A link, a list, a quote and a table get the class of their `ui-components-kit` component, and a status word becomes a Badge |
| `Widget.astro` | Renders the component of one widget node, with its argument |
| `markdown.ts` | `markdownNodes` renders Markdown to nodes with the repo links of `web/src/lib/markdown.ts`. `inlineNodes` removes the one paragraph around a short text |
| `Markdown.astro` | Renders a Markdown text of the site data as nodes, with no `set:html` |
| `Prose.astro` | The block around the part text. It styles the code blocks and the questions and answers of the FAQ. The other styles come from `ui-components-kit` |
| `Source.astro` | The "Download CSV" link of one CSV file of the site data |
| `markdown.test.ts` | The repo links, the inline text, the prose block and the CSV link |
| `home.ts` | `homeParts` reads each part in the order of the `parts` site data. It gives the kicker, the title, the lead, the text before the first `h2`, and one section for each `h2`. It expands `{{faq}}`, `{{todos}}` and `{{sidecar}}` to nodes first, because their `h2` headings are sections. It gives each part, section, `h3` and `h4` a unique id, as the old page did |
| `home.test.ts` | The ids, the sections and the parts of `home.ts` |
| `diagrams.test.ts` | The `web/src/pages/diagrams/[name].svg.ts` page: the static paths of `docs/diagrams/` and the SVG response |
| `page.test.ts` | Renders `web/src/pages/index.astro` with the Astro Container API and the synthetic site data |
| `tables.css` | Keeps a link to a decision record, such as `ADR 0009`, on one line in a table. A link that shows a file path can still wrap |
| `Nodes.test.ts` | Renders `Nodes.astro` with the Astro Container API: void elements, code blocks, escaped text and a widget with no component |
| `registry.test.ts` | Each name of each part page is in the registry, each registry name is on a page, and each name has a component |

- **Add a widget:** add its name to `widgetNames`, then add its component to `widgetComponents`.
- **Tests:** a widget test mocks `web/src/data` with `web/src/data/tests/fixtures/site-data.fixtures.ts`, because `make check` runs the tests before `make web-data` writes the site data.
- **Check:** `pnpm exec vitest run src/features/presentation` in `web/`.
