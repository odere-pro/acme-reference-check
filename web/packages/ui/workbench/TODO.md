---
description: "Open items of the design system workbench."
tags: [todo, design]
timestamp: 2026-12-15T14:20:00Z
---

# TODO: workbench

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add a `default` and a `long` fixture to each component and layout, then make the gap test strict | The test "R-S6 reports the gaps of the package" in `registry.test.ts` lists the gaps and does not fail. Card W19b changes it to `expect(gaps(registry)).toEqual([])` | owner |
