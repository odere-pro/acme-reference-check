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
| `faq.ts` | `faqGroups` gives each role with its questions and answers. It stops when the numbers are not in order. `questionId` gives the ID `q<number>` of a question. This file loads no site data, so the search can use it |
| `nodes.ts` | `faqNodes`: the role chips first, as the widget `{{faq: roles}}`, then `faqItems`: a heading for each role, then each question and answer, as nodes. Each question has the ID `q<number>` and a link `Q<number>` to that ID. `answerParts` splits the `Source:` sentence from the answer, and the source shows in a line of its own. The page splits the part at these headings, so each role is a section |
| `Roles.astro` | The role chips: "All" and one chip for each role, with the count of the shown questions. The chips stay hidden until the script runs |
| `roles.ts` | `bindRoles` shows the section of one role and hides the other sections and their links in the contents list. A link or an address that goes to a hidden question shows all roles again |
| `Faq.astro` | The `{{faq}}` widget: renders the chips and `faqItems`. With the argument `roles`, it renders only the chips. `presentation/Prose.astro` styles the questions and the answers, because the page renders `faqNodes` directly |
| `widget.test.ts` | The FAQ widget with the Astro Container API and the synthetic site data, and the split of the source |
| `roles.dom.test.ts` | The chips, the hidden sections and the link to a hidden question, in happy-dom |
| `faq.test.ts` | The groups and the stop on a gap |

- **Check:** `pnpm exec vitest run src/features/faq` in `web/`.
