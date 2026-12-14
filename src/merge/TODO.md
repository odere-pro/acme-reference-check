---
description: "Open items of merge."
tags: [todo, merge]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: merge

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Document the evidence of `conflict` and of a record medicine | `_medication` in `src/merge/findings.py` keeps the quote for a `conflict`. A medicine from the record has `ehr_hint` and no evidence. `AGENTS.md` lines 22 to 24 do not say this | owner |
| Kill 3 surviving mutants | `make mutation` on 2026-12-09: merge.findings.x__medication__mutmut_5, merge.findings.x__medication__mutmut_6, merge.findings.x_merge__mutmut_21 survive. `docs/mutation.md` shows each change. Run `make mutation` again to confirm them on the current code | owner |
