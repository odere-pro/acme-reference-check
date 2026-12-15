---
description: "The team profile of the change-scoped CI: the lanes, the gates and the red lines."
tags: [plan, ci]
timestamp: 2026-12-15T22:23:00Z
---

# Team profile: change-scoped CI

**Bottom line:** each card session reads this file first. It takes each project fact from this file, from `docs/plan/ci/TASKS.md` and from R-S7 in `spec/02-compiled-spec.md`.

## Audience

- Users: the people and the agents that push PRs. They want a short CI run and a clear reason for each test.
- Judges: the owner approves the plan and each merge.

## Lanes

| Lane | Builder agent | Gate command |
|---|---|---|
| code | developer | `make check` |
| docs | document-author | `make lint-style` |
| qa | qa | `make check` |

## Gates

| Gate | Command | Proof |
|---|---|---|
| repo gate | `make check` | exit code 0 |
| slice | `make slice-check BASE=origin/w-ci-plan REPORT=1` | 300 production lines or less, 1 requirement ID |
| test plan | `make plan BASE=origin/main` | exit code 0, from card T3 |
| workflow lint | `make lint-workflows` | exit code 0, from card T6 |

## Red lines

| Line | Rule | Proof command |
|---|---|---|
| RL-1 | No eval and no `eval`-marked test runs in CI | `grep -n eval .github/workflows/ci.yml` shows only the guard step |
| RL-2 | When the selector is not sure, it selects the full suite | `scripts/tests/test_select_tests.py` |
| RL-3 | Tests stay offline and deterministic (hard rule 7) | `make test` |
| RL-4 | The required checks keep the names `check` and `privacy` | `gh pr checks <n>` |
