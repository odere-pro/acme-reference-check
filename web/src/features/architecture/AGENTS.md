---
description: "The architecture feature: the diagrams, the latency budget and the NFR table."
tags: [agents, presentation]
timestamp: 2026-12-15T01:38:54Z
---

# web/src/features/architecture

**Bottom line:** this feature maps the diagrams, the latency budget and the NFR table. `diagrams.ts` turns each scalable vector graphics (SVG) file of `docs/diagrams/` into nodes. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of the design system package.

## How

| File | What it holds |
|---|---|
| `diagrams.ts` | `diagram` gives each id of an SVG a prefix with the diagram name and takes the caption from its `title`. An element outside the SVG allow list of `web/src/lib/nodes.ts` stops the build |
| `latency.ts` | `latencyProps`: the steps, the sum, the target from `docs/architecture.md` and the measured p95 |
| `nfr.ts` | `markNfr` makes the words Target and Measured bold in each cell |
| `architecture.test.ts` | The ids, the SVG attribute names, the latency props and the NFR marks |

- **Check:** `npx vitest run src/features/architecture` in `web/`.
