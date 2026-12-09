---
description: "Open items of audit."
tags: [todo, audit]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: audit

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Document the closed `result` codes | `result` in `src/audit/line.py` line 87 allows 5 codes only. A new code raises `AuditFieldError`, and the command stops with no audit line. `AGENTS.md` does not say this | owner |
