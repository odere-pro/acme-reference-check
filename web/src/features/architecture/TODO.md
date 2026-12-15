---
description: "Open items of the architecture feature."
tags: [todo, presentation]
timestamp: 2026-12-15T01:38:54Z
---

# TODO: web/src/features/architecture

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Render the diagrams with the Figure component, the latency with the BarChart component and the NFR table with `Nodes.astro`, and map `{{diagram}}`, `{{latency}}` and `{{nfr}}`. Show the `Sources:` line of the NFR table from `architecture.nfr.sources` | The components come with cards W6 and W7 of `docs/plan/astro/TASKS.md`. `web/packages/ui/index.ts` does not export them yet | developer |
