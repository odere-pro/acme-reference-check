---
description: "Open items of bundle."
tags: [todo, bundle]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: bundle

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add the missing `authoredOn` to the rules | `AGENTS.md` line 26 lists the causes of `BadBundle`. `src/bundle/adapter.py` lines 75 and 76 also raise `BadBundle` for a `ServiceRequest` with no `authoredOn` | owner |
| Load `bundle.adapter` only when a caller asks for it | `bundle/__init__.py` imports `bundle.adapter`, so `import rules` loads `fhir` at run time. The import contract of ADR 0003 forbids `fhir` in the core, but it sees only `bundle.model`. The fix changes the imports in `pipeline`, `cli` and `api` | owner |
