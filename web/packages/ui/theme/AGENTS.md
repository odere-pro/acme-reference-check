---
description: "The global theme: the local fonts, the base styles, the type, the code classes and the print style."
tags: [agents, design]
timestamp: 2026-12-15T01:06:10Z
---

# theme

**Bottom line:** `theme.css` is the one global style sheet of the package. A layout imports it once. It uses only the `--ui-` variables of the tokens.

## Why

The elements of a page, for example the headings, the links and the code blocks, have the same look on each page. A component keeps its own styles scoped.

## How

| File | What it holds |
|---|---|
| `theme.css` | Loads `tokens.css` and then each file below, in this order |
| `fonts.css` | JetBrains Mono, Regular and Medium, from the local files in `fonts/` |
| `fonts/OFL.txt` | The licence of the fonts (SIL Open Font License 1.1). It must stay next to the font files |
| `base.css` | The box model, the page ground, the links, the focus ring, the buttons and the reduced motion |
| `type.css` | The headings, the text blocks, the lists, the quotes and the `details` element |
| `code.css` | The code blocks, the `tok-` classes of a code highlighter and the `terminal` class |
| `print.css` | One column and no frame padding on paper |

## Rules

- **Code classes:** a code highlighter writes the classes `tok-cmd`, `tok-flag`, `tok-string`, `tok-var`, `tok-op` and `tok-comment`. It writes no `style` attribute.
- **Colours:** a theme file has no colour value. `theme.test.ts` checks this.
