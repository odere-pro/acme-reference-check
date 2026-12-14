---
description: "Open items of bundle."
tags: [todo, bundle]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: bundle

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Load `bundle.adapter` only when a caller asks for it | `bundle/__init__.py` imports `bundle.adapter`, so `import rules` loads `fhir` at run time. The import contract of ADR 0003 forbids `fhir` in the core, but it sees only `bundle.model`. The fix changes the imports in `pipeline`, `cli` and `api` | owner |
