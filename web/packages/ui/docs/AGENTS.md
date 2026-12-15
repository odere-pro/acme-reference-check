---
description: "The guideline text of odere_ds: one Markdown file for each guideline. The workbench shows each file as a page."
tags: [agents, design]
timestamp: 2026-12-15T13:54:58Z
---

# docs

**Bottom line:** this folder holds the guidelines of the package as Markdown. Each file names real tokens and components and points at their source. It copies no value, count or line number.

## Why

Architecture decision record (ADR) [0026](../../../../docs/adr/0026-design-system-workbench.md) makes the workbench read `docs/*.md` of the package for the text of its guideline pages. Thus the text moves with the package and has one home.

## How

| File | What it covers |
|---|---|
| [principles.md](principles.md) | The rules that each part of the package obeys |
| [accessibility.md](accessibility.md) | WCAG 2.2 AA, the keyboard, the focus and the contrast |
| [text-style.md](text-style.md) | Simplified Technical English (STE) in each label and each page |
| [layout.md](layout.md) | The frame, the screens and the space tokens |
| [motion.md](motion.md) | The times, the transitions and the reduced motion |
| [data-display.md](data-display.md) | The tables, the charts and the badges |

## Rules

- **Frontmatter:** each file starts with `description`, `tags` and `timestamp`. The workbench uses the `description` as the summary of the page.
- **No copies:** name a token, a component or a file. Do not copy its value. Read the value in the source.
- **No project facts:** the text names only parts of the package. It names no word, number or path of a site that uses the package.
- **Source first:** when the code and a guideline do not agree, the code is the fact. Correct the guideline in the same change.
