---
description: "Open items of pipeline."
tags: [todo, pipeline]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: pipeline

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Correct the composition rule in `AGENTS.md` | Lines 9 and 24 say that `pipeline` is the only place where features meet and that no feature imports it. `main` in `src/cli/main.py` also wires `audit`, `gateway` and `pipeline`, and imports `pipeline.wiring` | owner |
| Move the file reads out of the core | `rules.load_rules` and `extract.load_prompt` read files. Architecture decision record (ADR) 0011 needs the import gate: no core module imports `config.loader`. The card after the load-once card does it | owner |
