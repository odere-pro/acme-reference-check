---
description: "The principles of odere_ds: one source for the look, no project facts, server render first and a strict Content Security Policy (CSP)."
tags: [docs, design]
timestamp: 2026-12-15T13:54:58Z
---

# Principles

**Bottom line:** the look comes only from the tokens. The text and the numbers come only from props and slots. Each page renders on the server, obeys the strict Content Security Policy (CSP) and is accessible.

## Why

A designer can change the full look in one file. Another site can use the package with no change. A reader with a keyboard or a screen reader can use each page.

## How

### 1. One source for the look

- `tokens/tokens.json` holds each colour, size, font and time. See [tokens/AGENTS.md](../tokens/AGENTS.md).
- A style uses only a `--ui-` variable from `tokens/tokens.css`. Do not write a hex colour or a length in a component.
- `npm run lint:tokens` finds each `var(--ui-*)` that has no token.
- To change the space of a component, point the component at another token. Do not change a `gap` value.

### 2. No project facts

- A component holds no project word, number or repo path. Its text and its numbers come in through props and slots.
- The fixtures in `X.fixtures.ts` give the example props. See [components/AGENTS.md](../components/AGENTS.md).

### 3. Server render first

- Each component renders at build time. The reader gets HTML and CSS first.
- A script only binds a behaviour from `behaviours/`. See [behaviours/AGENTS.md](../behaviours/AGENTS.md).
- The text and the data of a page show with no JavaScript (JS). `ModeSwitch`, `FilterBar` and `CopyButton` need JS to work.

### 4. Strict Content Security Policy

- The site sends a strict CSP with each page. The workbench pages obey the same CSP. See architecture decision record (ADR) 0026.
- Do not write a `style` attribute or an inline event handler.
- A behaviour builds nodes with `createElement` and `textContent`. It does not use `innerHTML`.

### 5. Access for all

- Each page meets the Web Content Accessibility Guidelines (WCAG) 2.2, level double A (AA). See [accessibility.md](accessibility.md).
- Colour is never the only sign of a state or a series.

### 6. Plain words

- Each text obeys Simplified Technical English (STE). See [text-style.md](text-style.md).

### 7. Small parts and one home for each fact

- A component has one folder with a fixed set of files. [components/AGENTS.md](../components/AGENTS.md) gives the files and the size limit.
- The workbench reads the package files. It holds no copy of a token, a fixture or a prop.
- A guideline names a token or a component. It does not copy a value. Read the value in the source.

## Other guidelines

| Guideline | What it covers |
|---|---|
| [accessibility.md](accessibility.md) | WCAG 2.2 AA, the keyboard, the focus and the contrast |
| [text-style.md](text-style.md) | Simplified Technical English (STE) in each label and each page |
| [layout.md](layout.md) | The frame, the screens and the space tokens |
| [motion.md](motion.md) | The times, the transitions and the reduced motion |
| [data-display.md](data-display.md) | The tables, the charts and the badges |
