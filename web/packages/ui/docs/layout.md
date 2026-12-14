---
description: "The layout of odere_ds: the frame of 3 columns, the screen sets of the tokens, the type scale and the space tokens."
tags: [docs, design]
timestamp: 2026-12-15T13:54:58Z
---

# Layout

**Bottom line:** the `Frame` layout puts each page in place. The `screen-` sets of the tokens change the widths and the heading sizes for each screen. Use the `space` tokens for the space between blocks and the `gap` tokens for fine space inside a component.

## Why

Each page has the same frame, the same text width and the same rhythm on each screen. A designer changes a width or a space in `tokens/tokens.json` only.

## How

### Frame

- `Frame` has 3 columns: the left slot, the main slot and the right slot. See [layouts/Frame/AGENTS.md](../layouts/Frame/AGENTS.md).
- `width.left` and `width.right` set the side columns. The left and the right columns stay in place when the reader scrolls.
- `width.frame` sets the maximum width of the main content. `width.measure` sets the maximum width of a text block in `Part` and `DocLayout`.
- `size.gutter` sets the side space of the main slot, between two `gap` tokens.
- `size.tail` gives empty space after the last part, so the last section can scroll to the top.
- `layer.sticky` puts the left slot of `Frame` over the content on a mobile screen.

### Screens

The `breakpoint` tokens name the screens. A `screen-` set changes some tokens below or from a breakpoint. See [tokens/AGENTS.md](../tokens/AGENTS.md).

| Set | Where it applies | What it changes |
|---|---|---|
| `screen-wide` | From `breakpoint.wide` | Wider columns and a wider text |
| `screen-laptop` | Below `breakpoint.desktop` | Narrower columns and a narrower text |
| `screen-narrow` | Below `breakpoint.laptop` | A narrower left column |
| `screen-mobile` | Below `breakpoint.mobile` | Smaller headings |

- Below `breakpoint.laptop`, `Frame` hides the right column.
- Below `breakpoint.mobile`, `Frame` shows one column. The left slot stays at the top.
- On paper, `Frame` shows one column and hides the side columns. `theme/print.css` removes the padding of the page.
- A CSS `@media` rule cannot read a CSS variable. The build writes the breakpoint values into the `@media` rules of `tokens/tokens.css`. A component that needs a `@media` rule uses the same widths.

### Space

| Token group | Use |
|---|---|
| `space.1` to the last `space` step | The space between blocks, parts and sections. The steps grow by the golden ratio |
| `gap` | The fine space inside a component. The name gives the value in pixels. Do not change a `gap` value |
| `border` | The width of a line: `border.thin`, `border.thick` and `border.chart` |
| `radius` | The corners: `radius.sm`, `radius.key` and `radius.pill` |

- To change the space of a component, point the component at another token.
- A component sets its own outer space with a `space` or a `gap` token. Keep the same token for the same kind of block.

### Type

- The `size.font.step-` tokens are the type scale. `step-0` is the body text. Each step is a fixed value, not a calculation.
- `size.heading.1`, `size.heading.2` and `size.heading.lead` point at the steps. `screen-mobile` makes them smaller.
- The `size.font.` tokens with a name, for example `size.font.table` and `size.font.sm`, are fixed sizes outside the scale. Some are for one part, and some are shared.
- `leading.text` sets the line height of the body text, from `ratio.phi`. The other `leading` tokens set the line height of headings, the lead, code, side columns, labels and badges.
- `font.sans` is the body font. `font.mono` is the font of code, labels, badges and the side columns.
