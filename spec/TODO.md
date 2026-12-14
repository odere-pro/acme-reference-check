---
description: "Open items of spec."
tags: [todo, spec]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: spec

**Bottom line:** 10 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Approve the intent of 11 Must requirements | The kit 0.3 `make verify` printed "Intent not approved: 11 (Must: 11)" | Owner |
| Build R-S1, R-S2 and R-S3 | The kit 0.3 `make verify` showed "not built" for the three IDs | Owner |
| Confirm the 18 written review answers | `docs/reg-review.md` holds 9 answers "Not decided. Gate before real data" | QA and RA |
| Add a users and user experience spec | `spec/` has no users spec. It holds the brief requirements and the source check only | Owner |
| Add a check of each brief requirement | No file holds a state per brief requirement. The kit 0.3 `make verify` traced the R- IDs only | Owner |
| Add a data generator | `data/` holds the 20 bundles of the pack and no generator | Owner |
| Add a realism data set and a user experience data set | The pack holds the 20 eval bundles only | Owner |
| Run a model comparison in this repo | `spec/04-models.md` copies the comparison of 21 model runs from the pack. `eval/RESULTS.md` has the results of 1 model | Owner |
| Resolve the failed threshold of R-M11 | The kit 0.3 `make verify` showed "eval failed"; `eval/RESULTS.md` has pass_k 0.933 below 0.95; decision S22 accepts it | Owner |
| Trace each requirement to its test again | Kit 0.4 removed the work log and `make verify`. `make lint-tests` checks that each test has a requirement mark, but no command lists each Must with its status | Owner |
