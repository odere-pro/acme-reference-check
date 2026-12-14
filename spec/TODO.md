---
description: "Open items of spec."
tags: [todo, spec]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: spec

**Bottom line:** 8 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Approve the intent of 11 Must requirements | The kit 0.3 `make verify` printed "Intent not approved: 11 (Must: 11)". The `Makefile` has no `verify` target now, and no spec file has an intent field. No tool shows the state now | Owner |
| Finish R-S1, R-S2 and R-S3 | `spec/02-compiled-spec.md` lines 117 to 119 hold the 3 rows. Test marks: R-S1 2, R-S2 6, R-S3 0. The R-S2 eval is an item of `eval/TODO.md`. R-S3 is an item of `src/rules/TODO.md` | Owner |
| Confirm the 18 written review answers | `docs/reg-review.md` holds 10 answers "Not decided. Gate before real data" | QA and RA |
| Add a users and user experience spec | `spec/` has no users spec. It holds the brief requirements and the source check only | Owner |
| Add a check of each brief requirement | No file holds a state per brief requirement. `make trace` lists the 12 R-M Musts only, not the B- brief requirements | Owner |
| Add a data generator | `data/` holds the 20 bundles of the pack and no generator | Owner |
| Add a realism data set and a user experience data set | The pack holds the 20 eval bundles only | Owner |
| Run a model comparison in this repo | `spec/04-models.md` copies the comparison of 21 model runs from the pack. `eval/RESULTS.md`, `eval/RESULTS.run2.md` and `eval/RESULTS.before.md` have the results of 1 model | Owner |
