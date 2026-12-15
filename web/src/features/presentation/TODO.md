---
description: "Open items of the presentation feature."
tags: [todo, presentation]
timestamp: 2026-12-15T01:03:20Z
---

# TODO: presentation

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Map each widget name to a component | `components.ts` maps the widgets of the overview, try, reference and architecture features only. The other components come with the next W15 cards of `docs/plan/astro/TASKS.md` | developer |
| Move the table and badge styles of the Markdown text from `Prose.astro` into the theme of `odere_ds` | `Prose.astro` copies the badge style of the Badge component, because the Markdown gives a `span` with a class and not a component. Two copies can drift | developer |
