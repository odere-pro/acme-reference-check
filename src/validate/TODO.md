---
description: "Open items of validate: the limits of the rule that refuses a quote from a sentence that speaks to the checker."
tags: [todo, validate]
timestamp: 2026-12-09T19:59:19Z
---

# TODO: validate

**Bottom line:** 1 open item. Remove an item when it is done.

The item is a limit of rule 2 in [AGENTS.md](AGENTS.md).

| Item | Why it is open | Who decides |
|---|---|---|
| Add injection cases to the labelled set | The `injection` count in `eval/cases.yaml` gives 1 injection case, case-19. Before the fix, on 2026-12-09, the real model obeyed 13 of 16 reworded sentences, in 1 run each. That number comes from a run with no record in `eval/` or `docs/`. The eval did not measure this, because case-19 has only the first wording | owner |
