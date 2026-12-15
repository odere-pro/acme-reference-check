---
description: "Open items of the design system workbench."
tags: [todo, design]
timestamp: 2026-12-15T14:20:00Z
---

# TODO: workbench

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Serve the isolated fixture pages | `workbench.json` lists `components/<name>/<fixture>/` and `layouts/<name>/<fixture>/`, but card W20 adds no route for them. They return 404 until card W20b adds `pages/fixture.astro` | W20b |
| Show the slot of a component on its page | The `CopyButton` page shows the button with no code block, so Copy has nothing to copy there. The `CodeCopy` pattern shows it with a code block. A fixture has props only and cannot give the slot | owner |
