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
| `Nodes.astro` | Renders the nodes of `web/src/lib/nodes.ts` as HTML elements, with no `set:html`. A `pre` becomes a `CodeBlock.astro`. A table cell that holds only a command also becomes a `CodeBlock.astro`, so a reader can copy the command. A command with an argument in a sentence, such as `make eval`, becomes a button that copies it. A command in a link or in a code block stays text. A link, a list, a quote and a table get the class of their `ui-components-kit` component, and a status word becomes a Badge |
| `callout.ts` | `calloutOf` finds a quote that starts with `Warning:` or `Before you start:`, and gives the label, the icon and the text of the callout |
| `part-links.ts` | `menuOf` gives the numbered sections and the `h3` titles of a part, for the menu and for the Toc. `nameOf` gives the name of a part with no number and no reading time |
| `PartMenu.astro` | The menu "On this page" at the top of a part. It shows only when the contents column is hidden |
| `TitleGlow.astro` | The glow and the grain behind the first part title, with the style of the PageTitle of the kit. The PageTitle takes only text as its title, so the page writes the header with this layer in it. Print and forced colours hide it |
| `PartEnd.astro` | The links at the end of a part: the part before, the part after and the source file |
| `PageFoot.astro` | The footer: the site name, the commit of the build and a link to the top |
| `CodeBlock.astro` | A code block with the CopyButton of `ui-components-kit`. The button is inside the block, at the top right, and the code keeps space for it. A long line wraps, so the block does not scroll. Use it for each code block that a reader can copy. The `name` tells a screen reader which code the button copies. The `language` shows as a small label on the top border of the block |
| `code-name.ts` | `codeName` makes the name of a Copy button from the code: no comment lines, and 80 characters or less. `isCommand` tells if a code text starts with a command of the repo, such as `make` or `refgap`. `isInlineCommand` tells if the text is a command with an argument. `languageLabel` gives the label of a code language: `shell`, `JSON` or `Python` |
| `copy-inline.ts` | `bindInlineCopy` copies the text of a command button on a click. It marks the button for 2 s and writes "Copied" and the command to the live region. It does nothing when the browser has no clipboard |
| `Widget.astro` | Renders the component of one widget node, with its argument |
| `markdown.ts` | `markdownNodes` renders Markdown to nodes with the repo links of `web/src/lib/markdown.ts`. `inlineNodes` removes the one paragraph around a short text |
| `Markdown.astro` | Renders a Markdown text of the site data as nodes, with no `set:html` |
| `Prose.astro` | The block around the part text. It gives each element the full width of the main column: it sets the token `--ui-width-measure` to 100%. It also keeps a short ID or file name on one line, and it styles the questions, the answers and the source lines of the FAQ. Inline code has the font and the size of its text, in italics, with the colour `--code-option`. The link `#` of a title shows on hover and on focus. The other styles come from `ui-components-kit`. It also holds the live region and the script of the command buttons, and it styles a command button as text with a dotted line |
| `markdown.test.ts` | The repo links, the inline text and the prose block |
| `home.ts` | `homeParts` reads each part in the order of the `parts` site data. It gives the label, the title, the lead, which the page does not show, the text before the first `h2`, and one section for each `h2`. It expands `{{faq}}` and `{{sidecar}}` to nodes first, because their `h2` headings are sections. It gives each part, section, `h3` and `h4` a unique id, as the old page did. Each `h3` gets a link `#` to its own id. `anchorLabel` gives the name of that link |
| `home.test.ts` | The ids, the sections and the parts of `home.ts` |
| `diagrams.test.ts` | The `web/src/pages/diagrams/[name].svg.ts` page: the static paths of `docs/diagrams/` and the SVG response |
| `page.test.ts` | Renders `web/src/pages/index.astro` with the Astro Container API and the synthetic site data |
| `fit-tables.ts` | `bindFit` marks a table with `data-fits` while the table is not wider than its column. Only such a table can have a sticky head, because a table that scrolls keeps its head in its own box |
| `fit-tables.dom.test.ts` | The mark of a table, in happy-dom |
| `tables.css` | Keeps a link to a decision record, such as `ADR 0009`, each column head, and the head cell of each table row on one line. The first text lines of the cells of a row are on one line. A link that shows a file path can still wrap. A cell of the class `long` has a minimum width, so short cells cannot squeeze it. A table that is then too wide scrolls. The head of a table that fits stays at the top of the window. A row has a background colour while the pointer is on it |
| `code.css` | The colours of the `code-` classes of `web/src/lib/highlight.ts`. Each mode uses only the tokens of `ui-components-kit` that have a contrast of 4.5 or more in that mode. It also puts the Copy button inside its code block and the language label on the top border. In a table cell, the block is small and the button shows only its icon |
| `copy-inline.dom.test.ts` | The copy of a command in a sentence, in happy-dom |
| `callout.test.ts`, `part-links.test.ts` | The callouts, and the menu and the names of the parts |
| `Nodes.test.ts` | Renders `Nodes.astro` with the Astro Container API: void elements, the Copy button of each code block, escaped text and a widget with no component |
| `registry.test.ts` | Each name of each part page is in the registry, each registry name is on a page, and each name has a component |

- **Add a widget:** add its name to `widgetNames`, then add its component to `widgetComponents`.
- **Tests:** a widget test mocks `web/src/data` with `web/src/data/tests/fixtures/site-data.fixtures.ts`, because `make check` runs the tests before `make web-data` writes the site data.
- **Check:** `pnpm exec vitest run src/features/presentation` in `web/`.
