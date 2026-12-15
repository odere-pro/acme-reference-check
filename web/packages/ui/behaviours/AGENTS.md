---
description: "The headless behaviours of the package: pure functions and binders that use the Document Object Model (DOM) only."
tags: [agents, design]
timestamp: 2026-12-15T01:06:10Z
---

# behaviours

**Bottom line:** each file holds the logic of one behaviour, with no style and no text of its own. A component calls the binder from its `<script>` module.

## Why

The logic is easy to test without a browser. The same logic can serve another component or another site.

## How

| File | What it does |
|---|---|
| `charts.ts` | The maths of the charts: the scale of a stacked bar and of a bullet bar, the percent with half to even, the first number of a text and the goal of a target |
| `copy.ts` | Copies the text of a code block and shows the done text or the failed text, then the label again |
| `csv-table.ts` | Reads comma separated values (CSV) into rows and records. A doubled quote is one quote |
| `progress.ts` | Finds the percent of the page that the reader passed, and sets the `value` of each progress bar and its text |
| `scrollspy.ts` | Finds the part and the section in view, marks their links, shows the section list of the part and updates the counter and the address |
| `filters.ts` | Shows the rows that have the tag of the pressed chip, and writes the count |
| `theme-panel.ts` | The loader of the theme panel. It opens the panel on the key `D` (with no Alt, Ctrl or Meta, and not in a field) or on the address part `#design`, and closes it on the next `D` when the focus is not in a field. The panel also closes on Escape and on its Close button. The `Frame` layout binds it when the `panel` option of the workbench is on. The panel itself loads with a dynamic `import()` |
| `mode.ts` | Finds the mode (stored choice first, then the system mode), switches it on a click or on a key, and stores the choice under the key `theme` |

## Rules

- **Document Object Model (DOM) only:** build nodes with `createElement` and `textContent`. Do not use `innerHTML`. Do not set a `style` attribute.
- **Keyboard:** a behaviour that makes a component act on a key exports `keyboard`, a list of `{ key, does }`. This includes Enter and Space on a native button that the binder uses. The component page of the workbench shows it as the keyboard table. Change the list when a binder handles a new key.
- **Binders:** a binder takes its window parts as an argument and returns a function that removes its listeners.
