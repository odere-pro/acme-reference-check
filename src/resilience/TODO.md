---
description: "Open items of resilience."
tags: [todo, src]
timestamp: 2026-12-14T10:24:48Z
---

# TODO: resilience

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add the gate "one thread owner" | ADR 0014 names the rule that only `resilience` imports `threading`, but no test checks it. Card D1 found no such AST test in `src/pipeline/tests/test_architecture.py`. Until a test exists, the reviewer checks it | owner |
