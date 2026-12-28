---
description: "The feature of the frequently asked questions: the questions and the answers of docs/faq.md, by role."
tags: [agents, presentation]
timestamp: 2026-12-15T01:47:57Z
---

# web/src/features/faq

**Bottom line:** `faq.ts` groups the frequently asked questions (FAQ) rows of the export by role and keeps the number of each question. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of the design system package.

## How

| File | What it holds |
|---|---|
| `faq.ts` | `faqGroups` gives each role with its questions and answers. It stops when the numbers are not in order |
| `nodes.ts` | `faqNodes`: a heading for each role, then each question and answer, as nodes. Each question has the ID `q<number>` and a link `Q<number>` to that ID. `answerParts` splits the `Source:` sentence from the answer, and the source shows in a line of its own. The page splits the part at these headings, so each role is a section |
| `Faq.astro` | The `{{faq}}` widget: renders `faqNodes`. `presentation/Prose.astro` styles the questions and the answers, because the page renders `faqNodes` directly |
| `widget.test.ts` | The FAQ widget with the Astro Container API and the synthetic site data, and the split of the source |
| `faq.test.ts` | The groups and the stop on a gap |

- **Check:** `pnpm exec vitest run src/features/faq` in `web/`.
