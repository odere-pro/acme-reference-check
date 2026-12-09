---
description: "Open items of bundle."
tags: [todo, bundle]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: bundle

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Name the real caller of `load_bundle` | `AGENTS.md` line 24 says that `cli` calls `load_bundle`. `run_check` in `src/pipeline/wiring.py` line 69 calls it | owner |
| Add the missing `authoredOn` to the rules | `AGENTS.md` line 25 lists the causes of `BadBundle`. `src/bundle/adapter.py` line 94 also raises `BadBundle` for a `ServiceRequest` with no `authoredOn` | owner |
