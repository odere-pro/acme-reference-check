---
description: "The design tokens in one Design Tokens Community Group (DTCG) file, and the build to tokens.css."
tags: [agents, design]
timestamp: 2026-12-15T00:57:51Z
---

# tokens

**Bottom line:** `tokens.json` is the only source of each colour, size, font and time of the package. `pnpm run tokens` writes `tokens.css`. Do not edit `tokens.css`.

## Why

One file holds the full look. Figma Tokens Studio reads and writes this file, so a designer can apply a new theme without a code change.

## How

`tokens.json` has the multi-set form of Tokens Studio. Each token has `$type` and `$value`. `$themes` gives one theme for each mode. A value in braces, for example `{size.font.step-3}`, is an alias. The build writes the variable name from the path: `color.on-bar` becomes `--ui-color-on-bar`.

| Set | Where the build writes it |
|---|---|
| `core` | `:root`. The fonts, the golden ratio type scale, the spacing, the widths, the breakpoints and the times |
| `mode-dark` | `:root` and `:root[data-theme="dark"]`. Dark is the default mode |
| `mode-light` | The system light mode when no dark choice is stored, and `:root[data-theme="light"]` |
| `print` | `@media print`. The 12 colours of the page ground, the text and the states. The series colours keep the current mode |
| `screen-laptop` | Below the `desktop` breakpoint |
| `screen-wide` | From the `wide` breakpoint |
| `screen-narrow` | Below the `laptop` breakpoint |
| `screen-mobile` | Below the `mobile` breakpoint |

| File | What it does |
|---|---|
| `build.ts` | Turns the sets into CSS. It stops when an alias points to no token. `screenQueries` gives the media query of each screen set |
| `contrast.ts` | `contrast` gives the contrast ratio of two colours. `PAIRS` lists each text colour and its ground, and `AA` is the limit of 4.5:1. `contrastFailures` names each pair below `AA` in each mode. The test of the tokens, the colour page of the workbench and the save endpoint of `ds serve` use the same pairs |
| `lint.ts` | Finds each `var(--ui-*)` in a `.astro`, `.css` or `.ts` file that has no token |
| `cli-build.ts`, `cli-lint.ts` | The commands `pnpm run tokens` and `pnpm run lint:tokens`. Give more folders to the lint, for example `pnpm run lint:tokens ../../src`, to check the site that uses the package |
| `tokens.css` | Generated. Not in Git |

## Rules

- **Fine gaps:** the `gap` group is a fixed scale of the small sizes of the old style sheet. Its names give the value, as in a numeric scale. Do not change a `gap` value. To change the space of a component, point the component at another token.
- **Print theme:** in Tokens Studio, the print theme shows on the light set. On a page, the print colours sit on the current mode.
- **Contrast:** each text colour has a contrast of 4.5:1 or more on its ground, in each mode.
- **Change:** a new token or a new value is a minor version in `CHANGELOG.md`. A removed or renamed token is a major version.
