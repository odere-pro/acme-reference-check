---
description: "Open items of the presentation feature."
tags: [todo, presentation]
timestamp: 2026-12-15T01:03:20Z
---

# TODO: presentation

**Bottom line:** 4 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Move the table and badge styles of the Markdown text from `Prose.astro` into the theme of `odere_ds` | `Prose.astro` copies the badge style of the Badge component, because the Markdown gives a `span` with a class and not a component. Two copies can drift | developer |
| Add a CopyButton to each code block of the part text | The old page added a Copy button to each `pre` with a script. `Nodes.astro` renders a `pre` with no button. Only the `{{pulls}}` widget has one | developer |
| Colour the shell code blocks with the `tok-` classes of the theme | The old page coloured each shell block with `scripts/site_code.py`. The new page shows the code in one colour, so the screenshots of card W17 can differ | developer |
| Give an id to each heading that a widget component renders | `home.ts` gives an id to each `h3` and `h4` of the part text and of the node widgets. The old page also gave ids to the headings of the component widgets, such as "Models that do not pass" | developer |
