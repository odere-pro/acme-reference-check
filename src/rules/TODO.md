---
description: "Open items of rules."
tags: [todo, rules]
timestamp: 2026-12-08T20:30:35Z
---

# TODO: rules

**Bottom line:** 3 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Second specialty checklist (R-S3) | `src/rules/checklists/` holds only `cardiology.yaml`. No test has the mark R-S3 | owner |
| Correct the `codes` rule of a `lab` element | `AGENTS.md` line 27 says that a `lab` element needs `codes`. `ChecklistElement` in `src/rules/schema.py` line 20 gives `codes` an empty default and does not check it. With no codes, `_lab` in `src/rules/record.py` finds no lab | owner |
| Kill 2 surviving mutants | `make mutation` on 2026-12-09: rules.checklist.xǁRulesǁelement__mutmut_2, rules.record.x__lab__mutmut_6 survive. `docs/mutation.md` shows each change. Later commits changed the rules code, so run `make mutation` again to get the current IDs | owner |
