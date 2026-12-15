---
description: "The data review feature: the review table of the eval cases with the masked referral notes, and the eval evidence."
tags: [agents, presentation]
timestamp: 2026-12-15T01:43:51Z
---

# web/src/features/data-review

**Bottom line:** `review.ts` joins each review row to its masked note, and `verdicts.ts` marks the verdict cells of the evidence. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0013](../../../../docs/adr/0013-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of the design system package.

## How

| File | What it holds |
|---|---|
| `review.ts` | `reviewNotes` gives one masked note for each case and stops when a note is missing. `facets` lists the filter values in the order of the old page: All, PASS, FAIL, then each tag as it first comes. `evidenceMarkdown` drops the Bottom line label |
| `verdicts.ts` | `markVerdicts` gives a cell such as `0.950 PASS` the class `good` or `bad` and a badge |
| `review.test.ts` | The notes, the filters, the label and the verdict marks |

- **Masked notes:** a note shows only the text of `notes.json`, which `scripts/site_export.py` masks with `privacy.mask`. The schema in `web/src/data/schema.ts` refuses a note with a personal identity number. Do not read a bundle here.

- **Check:** `npx vitest run src/features/data-review` in `web/`.
