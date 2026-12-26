---
description: "Open items of the presentation feature."
tags: [todo, presentation]
timestamp: 2026-12-15T01:03:20Z
---

# TODO: presentation

**Bottom line:** 3 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add a CopyButton to each code block of the part text | The old page added a Copy button to each `pre` with a script. `Nodes.astro` renders a `pre` with no button. Only the `{{pulls}}` widget has one | developer |
| Colour the shell code blocks | The old page coloured each shell block. The new page shows the code in one colour, and `ui-components-kit` 0.5.0 has no colours for code | developer |
| Give an id to each heading that a widget component renders | `home.ts` gives an id to each `h3` and `h4` of the part text and of the node widgets. The old page also gave ids to the headings of the component widgets, such as "Models that do not pass" | developer |
