---
description: "Open items of stage-prompts: the gaps of the prompts that need a decision of the owner."
tags: [todo, stage-prompt]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: stage-prompts

**Bottom line:** 10 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add a users and user experience spec to stage 1 | `spec/` has no users spec. Stage 1 writes the brief requirements and the source check only | Owner |
| Add a brief check to stage 10 | No file holds a state per brief requirement. `make verify` traces the R- IDs only | Owner |
| Record the approval of each Must | `make verify` prints "Intent not approved: 11 (Must: 11)". No file holds the approval fields of a Must | Owner |
| Add a data generator | `data/` holds the 20 bundles of the pack and no generator. The pack leaves out code on purpose | Owner |
| Add a realism data set and a user experience data set to the pack | The pack holds the 20 eval bundles only | Owner |
| Run a model comparison in this repo | `spec/04-models.md` copies the comparison of 21 model runs from the pack. `eval/RESULTS.md` has the results of 1 model | Owner |
| Build the web page, extra R-S1 | Stage 7 cut it at the stop point of minute 85: `eval/evidence.md`, the cut order | Owner |
| Add a mutation setup | `make mutation` needs a `[tool.mutmut]` section. `grep -c mutmut pyproject.toml` prints 0 | Owner |
| Give proof for the acceptance commands | `AGENTS.md` line 33 says that the acceptance commands of each stage file exit 0 in this repo. `stage-06.md` lines 85 and 86 and `stage-08.md` line 81 need `$PACK`, the input pack, and the pack is not in git | Owner |
| Remove the repeat of `00-rules.md` in `AGENTS.md` | `AGENTS.md` lines 26 and 28 repeat the fix rounds and the cards of `00-rules.md` lines 40 and 41 | Owner |
