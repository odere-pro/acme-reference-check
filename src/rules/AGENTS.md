---
description: "Checklist rules and the record check: code decides the facts that come from the record."
tags: [agents, rules]
timestamp: 2026-12-08T20:00:15Z
---

# rules

**Bottom line:** the checklist of the receiving unit and the record check. Code decides each fact here. No rule calls a model.

## Why

The record holds facts that a model must not guess: the active medicines and the age of a lab. Code reads them from the referral and gives them to the merge step (R-M2, R-M3).

## How

| File | What it holds |
|---|---|
| `schema.py` | The closed schemas `Checklist` and `ChecklistElement`. `config` reads the checklist file with them |
| `checklist.py` | `Rules`: the loaded checklist, the element order, the terms of each element. `config.files.load_rules` loads it |
| `record.py` | `record_check` and `record_facts`: count of active medicines, newest lab and its age |
| `checklists/cardiology.yaml` | The checklist: elements, lab codes, maximum lab age, element terms |

- **Rules:** a lab older than `max_lab_age_days` is `outdated`. A lab at the limit is recent. Age counts from the referral date.
- **Rules:** a lab dated after the referral date is not recent. The newest lab on or before the referral date decides. When each lab is after the referral date, the fact is `outdated`.
- **Rules:** a medicine counts only when its status is `active`. An element with `record: none` has no record fact.
- **Add an item:** add an element to the checklist file. The fields follow the closed schema in `src/rules/schema.py`. A `lab` element needs `max_lab_age_days` and `codes`.
- **Add an item:** a new record kind needs a function in `record.py` and a rule in `src/merge/findings.py`.
- **Terms:** `terms` is optional. If an element has terms, the quote of that element must contain one of them (rule 4 in `src/validate/AGENTS.md`). A blank term or a repeat in another letter case gives `bad_checklist`.
- **Version:** change `version` when a change to the file changes a result. The version goes into the output and the audit line.
- **Run:** `uv run pytest src/rules`: runs the tests of this folder.
- **Tests:** `src/rules/tests/`: checklist schema, lab age limit and medicine count.
- **Docs:** [compiled spec](../../spec/02-compiled-spec.md) for R-M2 and R-M3.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `record.py` | `_lab` | A lab older than the limit is outdated; a lab at the limit is recent. Age counts from the referral date. |
