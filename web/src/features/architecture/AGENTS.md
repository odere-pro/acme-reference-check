---
description: "The architecture feature: the diagrams, the latency budget and the NFR table."
tags: [agents, presentation]
timestamp: 2026-12-15T01:38:54Z
---

# web/src/features/architecture

**Bottom line:** this feature maps the diagrams, the latency budget and the NFR table. `diagrams.ts` turns each scalable vector graphics (SVG) file of `docs/diagrams/` into nodes. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of `ui-components-kit`.

## How

| File | What it holds |
|---|---|
| `diagrams.ts` | `diagram` gives each id of an SVG a prefix with the diagram name and takes the caption from its `title`. An element outside the SVG allow list of `web/src/lib/nodes.ts` stops the build. `figureLinks` changes each diagram widget into a link to the figure of that diagram |
| `latency.ts` | `latencyProps`: the steps, the sum, the target from `docs/architecture.md` and the measured p95. `latencyBars`: the label of each bar with its value, the unit, the text of the target with its value and the height of the target line |
| `nfr.ts` | `markNfr` makes the words Target and Measured bold in each cell |
| `Diagram.astro` | The `{{diagram: name}}` widget: the SVG of `docs/diagrams/<name>.svg` in a Figure, with its title as the caption, or with the `caption` that a doc gives. With a caption, the ids have the prefix `doc-`, so a diagram can show 2 times on the home page with no repeated id. The style maps each colour of the SVG to a colour of `diagram-colours.css`, so the diagram follows the mode. The docs pages show their diagrams through this widget too, so the colour map has one home. On a narrow page, `web/src/layouts/site-frame.css` gives the diagram a minimum width, and the diagram scrolls |
| `large-diagram.ts` | `bindLargeDiagrams`: the "Open large" button moves the diagram into a dialog of the full window. The Close button, the Escape key or a click outside the diagram puts it back. The diagram moves and is not copied, so each id stays unique |
| `large-diagram.dom.test.ts` | The move into the dialog and back, in happy-dom |
| `diagram-colours.css` | The colours of the diagrams for the dark mode, the light mode and print, and how far a diagram goes into the margin of the page |
| `Nfr.astro` | The `{{nfr}}` widget: the NFR table with the marks of `nfr.ts`, and the sources as a numbered list with the label "Sources" |
| `Latency.astro` | The `{{latency}}` widget: the BarChart of the latency budget, the target and the measured p95. Each bar label has its value, and the target line has its own text, such as "Target 2 s". The kit puts the measured number on the target line when the two are near, so this file hides that number. The style sets the height of the plot |
| `Design.astro`, `Patterns.astro`, `PatternWhy.astro` | The `{{patterns}}` and `{{pattern_why}}` widgets: the Markdown of the `architecture` site data. `{{pattern_why}}` has the heading "Why each pattern", and `{{patterns}}` has no heading |
| `nodes.ts`, `Sidecar.astro` | The `{{sidecar}}` widget: `sidecarNodes` gives the heading and the Markdown of the sidecar as nodes. `docImages` finds its diagram paragraphs, and `figureLinks` shows each one as a link to its figure, because the architecture part shows each diagram one time. The sidecar text has `##` headings, and the page makes each one a section |
| `widgets.test.ts` | Each widget with the Astro Container API and the synthetic site data |
| `architecture.test.ts` | The ids, the SVG attribute names, the latency props and the NFR marks |

- **Check:** `pnpm exec vitest run src/features/architecture` in `web/`.
