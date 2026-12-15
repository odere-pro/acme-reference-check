---
description: "Open items of the docs pages feature."
tags: [todo, docs]
timestamp: 2026-12-15T02:02:03Z
---

# TODO: web/src/features/docs-pages

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Render the docs pages with DocLayout and Toc, and remove the plain navigation of `src/pages/docs/[...slug].astro` | The layouts come with card W9 of `docs/plan/astro/TASKS.md`. `web/packages/ui/index.ts` does not export them yet | developer |
| Link a doc to its docs page, not to GitHub | `src/lib/repo-links.ts` links each repo file to GitHub, also a doc that has a docs page | owner |
