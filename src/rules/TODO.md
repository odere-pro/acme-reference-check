---
description: "Open items of rules."
tags: [todo, rules]
timestamp: 2026-12-08T20:30:35Z
---

# TODO: rules

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Second specialty checklist (R-S3) | `src/rules/checklists/` holds only `cardiology.yaml`. `docs/history/core-trace.md` line 51 says "not built". | owner |
| Correct the `codes` rule of a `lab` element | `AGENTS.md` line 25 says that a `lab` element needs `codes`. `ChecklistElement` in `src/config/schema.py` gives `codes` an empty default and does not check it. With no codes, `_lab` in `src/rules/record.py` finds no lab | owner |
