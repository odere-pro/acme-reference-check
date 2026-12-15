---
description: "Merge step: the rules, the record and the checked model result become one finding per element."
tags: [agents, merge]
timestamp: 2026-12-08T20:11:42Z
---

# merge

**Bottom line:** one finding per checklist element, in checklist order. The record wins for facts. Code decides `conflict` and `outdated`.

## Why

The text and the record can disagree. One rule must settle each case, and a model does not settle it (R-M7).

## How

| File | What it holds |
|---|---|
| `findings.py` | `Finding`, `merge` |

- **Start:** each finding starts from the checked model item, with source `ai`. With no model item it is `unclear` with source `rule`. `ai` is `None` in a rules-only result.
- **Medicine:** a record medicine with text `stated_absent` gives `conflict`. The `conflict` keeps the quote of the text and gets `ehr_hint`, the number of active medicines (`_medication` in `findings.py`). With text `missing` or `unclear` it gives `present` from the record, with `ehr_hint` and no evidence.
- **Lab:** a record lab gives `present` or `outdated`, whatever the text says. Evidence is the lab date.
- **No record fact:** the text status stays. A quote that `validate` refuses as checker talk arrives as `missing`, so it stays `missing` ([ADR 0023](../../docs/adr/0023-checker-talk-gives-missing.md)).
- **Run:** `uv run pytest src/merge`: runs the tests of this folder.
- **Tests:** `src/merge/tests/`: each case of the table above.
- **Docs:** [compiled spec](../../spec/02-compiled-spec.md) for R-M7.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `findings.py` | module | The record wins for facts. Code decides `conflict` and `outdated`; no model decides them. |
| `findings.py` | `merge` | One finding per checklist element, in checklist order. |
