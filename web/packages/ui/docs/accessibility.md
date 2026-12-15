---
description: "The accessibility rules of odere_ds: the Web Content Accessibility Guidelines (WCAG) 2.2, the keyboard, the focus ring and the contrast."
tags: [docs, design]
timestamp: 2026-12-15T13:54:58Z
---

# Accessibility

**Bottom line:** each page meets the Web Content Accessibility Guidelines (WCAG) 2.2, level double A (AA), in the dark mode and in the light mode. The keyboard reaches each control. The focus ring always shows. Each text has a contrast of 4.5:1 or more on its ground.

## Why

Some readers use only a keyboard, a screen reader or a high zoom. The package gives each site the same access with no work on each page.

## How

### Gates

| Rule | Gate |
|---|---|
| Each text colour has a contrast of 4.5:1 or more on its ground, in the dark mode and in the light mode | The contrast test in `npm test`: `tokens/contrast.ts` and `tokens/contrast.test.ts` |
| No serious or critical WCAG 2.2 AA issue on a page, in each mode | A site that uses the package runs axe with the WCAG 2.2 AA tags on each built page |
| The keys and the buttons work in a browser | A site that uses the package runs a browser test on its pages |

axe does not find each issue. Also do the checks below by hand on the workbench.

### Contrast

- A text colour needs a contrast of 4.5:1 or more on `color.bg`, `color.surface` and `color.raised` (WCAG 1.4.3). This applies to `color.text`, `color.muted`, `color.link`, `color.accent` and the state colours `color.pass`, `color.fail`, `color.warn` and `color.neutral`. The test also checks `color.on-bar` on `color.done`.
- `color.faint` is for lines and quiet marks only. Do not use it for text that the reader must read.
- A mark that gives meaning needs a contrast of 3:1 or more on its ground (WCAG 1.4.11). This applies to the focus ring, a chart bar, a target line and the boundary of a control. The contrast test does not check these marks. Check them by eye in each mode.
- The `print` set gives the colours on paper. The contrast test does not check it. Check a change of a `print` colour by hand.

### Keyboard

- Use a native element for each control: `a` for a link, `button` for an action, `progress` for a progress bar. A native element gets the focus and the keys with no script.
- The tab order follows the order of the source. Do not set a positive `tabindex`.
- The key `T` switches the mode (`ModeSwitch`, `behaviours/mode.ts`). The key works only with no Alt, Ctrl or Meta key and outside a text field (WCAG 2.1.4). The `shortcut` prop changes the key.
- A new one-key shortcut obeys the same rule as `T`.

### Focus

- `theme/base.css` draws the focus ring on `:focus-visible`: a ring of `border.thick` in `color.accent`, with an offset of `border.thick`.
- Do not remove the focus ring. Do not hide the focus ring under another style.
- A sticky part must not hide the element with the focus (WCAG 2.4.11). `theme/base.css` sets `scroll-padding-top` from a `gap` token, with a larger value on a mobile screen. Change it when a sticky part gets taller.

### Pointer targets

- A control is 24 by 24 CSS pixels or more, or has that space around it (WCAG 2.5.8). Check the chips of `FilterBar`, `CopyButton` and the links of `PartNav` and `Toc` on a mobile screen.

### Screen readers

- Give each chart a name with the `title` prop of `BarChart` and `BulletChart`.
- Give each image a text with the `alt` prop of `Figure`.
- Give each table a `caption`. `Table` writes `scope="col"` on each head cell.
- `FilterBar` writes the count in a live region, so a screen reader reads the change.
- `ProgressBar` hides its value text from a screen reader, so the reader does not hear each scroll step. The native `progress` element gives the value.
- Use `VisuallyHidden` for words that only a screen reader needs, for example "opens a new tab".
- `ModeSwitch` gives a label that names the action, with the `toDark` and `toLight` props.

### Colour is not the only sign

- `Badge` says the state in its label. The tone colour only adds to the label.
- `Legend` names each series colour of a chart.
- A chart draws the target as a dashed line, so the target does not depend on colour.

### Motion

- The reduced motion setting stops each transition and each animation. See [motion.md](motion.md).
