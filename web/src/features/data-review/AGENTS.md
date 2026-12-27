---
description: "The data review feature: the review table of the eval cases with the masked referral notes, and the eval evidence."
tags: [agents, presentation]
timestamp: 2026-12-15T01:43:51Z
---

# web/src/features/data-review

**Bottom line:** `review.ts` joins each review row to its masked note, and `verdicts.ts` marks the verdict cells of the evidence. The feature holds no number of its own. Each number comes from the export in `web/src/data/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) keeps the project facts out of the design system. A feature maps the export data to the props of a component of `ui-components-kit`.

## How

| File | What it holds |
|---|---|
| `review.ts` | `reviewNotes` gives one masked note for each case and stops when a note is missing. `facets` lists the filter values in the order of the old page: All, PASS, FAIL, then each tag as it first comes. |
| `verdicts.ts` | `markVerdicts` shows the verdict of a cell such as `0.950 PASS` as a badge |
| `tones.ts` | The Badge tone of each result and status word, the filter labels and the table head with spaces |
| `Review.astro` | The `{{review}}` widget: the FilterBar, the DataTable of the cases, one `template` with the masked note and the masked FHIR bundle of each case. Each column stays on one line, but the text of `model misses` can wrap in a column with a minimum width |
| `cases.ts` | `bindCases`: a click, or the Enter key or the space key, on a case row shows its note in the panel under the table. A second click hides it. The open row has the `data-open` attribute, because axe does not allow `aria-expanded` on a table row. The panel is `aria-live` |
| `Evals.astro` | The `{{evals}}` widget: the DataTable of each eval metric with a Badge for each status. Each column stays on one line, but the text of `about` can wrap in a column with a minimum width |
| `widgets.test.ts` | The review and evals widgets with the Astro Container API, the synthetic site data and a CSV mock |
| `cases.dom.test.ts` | `bindCases` in happy-dom |
| `review.test.ts` | The notes, the filters, the label and the verdict marks |

- **Masked notes:** a note shows only the text of `notes.json`, which `scripts/site_export.py` masks with `privacy.mask`. The `bundle` field is the JSON of the FHIR bundle, with each text value masked. The schema in `web/src/data/schema.ts` refuses a note or a bundle with a personal identity number. The schema ignores the resource UUIDs of a bundle, because a UUID is not an identity number. Do not read a bundle file here.

- **Check:** `pnpm exec vitest run src/features/data-review` in `web/`.
