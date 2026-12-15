---
description: "The cards of the change-scoped CI: the test selector, the full-suite triggers and the evals out of CI."
tags: [plan, ci]
timestamp: 2026-12-15T22:23:00Z
---

# Tasks: change-scoped CI

**Bottom line:** 10 cards make CI run only the tests that a change can reach. The full suite runs on a push to `main`, on the `ci:full` label and on a manual run. No eval runs in CI. Each card is one branch and one PR into the integration branch `w-ci-plan`. A card has 300 production lines or less and 1 requirement ID: R-S7, or the ID of its row.

## Why

A run on `main` takes about 5.5 minutes, and each PR runs each test. The Playwright shards are the longest path. Most failed runs came from the eval hash test, which needs a real model. R-S7 in `spec/02-compiled-spec.md` sets the target.

## Cards

| id | title | files | requirement | acceptance commands | status |
|---|---|---|---|---|---|
| T0 | R-S7 and this task file | `spec/02-compiled-spec.md`, `spec/AGENTS.md`, `docs/plan/ci/` | R-S7 | `make docs`; `make check` | open |
| T1 | Evals out of CI: the pytest mark `eval` on `scripts/tests/test_results_fresh.py` and on `eval/tests/`; `make test` runs `-m "not eval"`; the local target `make eval-check` runs the eval tests, `label-check` and `test-hash`; a CI step fails when a workflow calls an eval target | `pyproject.toml`, `Makefile`, `scripts/tests/test_results_fresh.py`, `eval/tests/`, `eval/AGENTS.md`, `.github/workflows/ci.yml` | R-M11 | `make eval-check`; `make check` | open |
| T2 | Pytest in parallel with `pytest-xdist`; find the slow waits with `--durations=25` and fix them; set `TEST_CPU_BUDGET` again | `pyproject.toml`, `uv.lock`, `Makefile`, slow tests | R-S7 | `make test` 5 times; `make check` | open |
| T3 | The selector `scripts/select_tests.py`: changed files to the import graph (grimp) to the test folders; a path table in `devkit.toml [select]`; a global file gives `full`; it writes `out/plan.json`; `make plan` | `scripts/select_tests.py`, `scripts/tests/test_select_tests.py`, `devkit.toml`, `Makefile` | R-S7 | `make plan BASE=origin/main`; `make check` | open |
| T4 | `make test-changed`, `make web-test-changed`, `make why FILE=<path>`, `diff-cover` on the changed lines, and `make verify` | `Makefile`, `pyproject.toml`, `uv.lock` | R-S7 | `make verify BASE=origin/main`; `make check` | open |
| T5 | Playwright tags `@page:<slug>` and `@ds:<component>` on each test, and `make web-e2e-changed` that reads `out/plan.json` | `web/e2e/`, `Makefile` | R-S7 | `make web-e2e-changed`; `make web-e2e`; `make check` | open |
| T6 | CI jobs `plan`, `py-lint`, `py-test`, `web`, `e2e` (4 shards, browser cache, the `site-dist` artifact), `reg`, and the join job `check`; the full suite on the 3 triggers; `concurrency`; `persist-credentials: false`; `make lint-workflows` with actionlint and zizmor | `.github/workflows/ci.yml`, `Makefile` | R-S7 | `make lint-workflows`; `make check`; `gh pr checks <n>` | open |
| T7 | Pages deploys the `site-dist` artifact of a green full `ci` run on `main` through `workflow_run`, with a provenance attestation and a rollback input `ref` | `.github/workflows/pages.yml` | R-S4 | `make check`; `gh attestation verify` | open |
| T8 | `lefthook.yml`: pre-commit lints on the staged files, pre-push `make verify`; `make hooks` | `lefthook.yml`, `pyproject.toml`, `uv.lock`, `Makefile`, `CONTRIBUTING.md` | R-S7 | `make hooks`; `make check` | open |
| T9 | Docs: the test strategy, the full-suite triggers, how to read `out/plan.json`, the `ci:full` label | `docs/test-plan.md`, `docs/github-setup.md`, `CONTRIBUTING.md`, `AGENTS.md` | R-S7 | `make lint-style`; `make docs`; `make check` | open |

## Order

| Wave | Cards in parallel | Waits for |
|---|---|---|
| 1 | T0 | nothing |
| 2 | T1, T2, T3, T5, T7, T8 | T0 |
| 3 | T4, T6 | T3; T6 also waits for T1 and T5 |
| 4 | T9 | all |

The cards are siblings on `w-ci-plan`, not a stack. A card that has a conflict after a merge rebases one time onto `w-ci-plan`.

## Interface contract

Each card uses these names. A card does not change a name that another card owns.

| Item | Value | Owner card |
|---|---|---|
| Plan file | `out/plan.json` (not in git) | T3 |
| Plan keys | `full` (bool), `python` (list of test paths), `vitest` (bool), `e2e` (list of `@page:` and `@ds:` tags, or `["all"]`), `reasons` (list of `{path, rule, selects}`), `base` (git ref) | T3 |
| Pytest mark | `eval`: deselected by `make test`, `make check` and CI | T1 |
| Make targets | `plan`, `test-changed`, `web-test-changed`, `web-e2e-changed`, `why`, `verify`, `eval-check`, `hooks`, `lint-workflows` | T3, T4, T5, T1, T8, T6 |
| Make variables | `BASE` (git ref, default `origin/main`), `FULL=1` (selects all) | T3 |
| Playwright tags | `@page:<slug>` from `web/e2e/pages.ts`; `@ds:<component folder name>` of `web/packages/ui/components/` | T5 |
| CI artifact | `site-dist`: `web/dist` after `make web-verify` | T6, read by T7 |
| CI label | `ci:full` | T6 |
| Dispatch input | `suite`: `changed` or `full` | T6 |
| Required checks | `check` and `privacy` keep their names | T6 |

## Full suite

- The plan gives `full: true` on a push to `main`, on the `ci:full` label and on a manual run with `suite=full`.
- The plan also gives `full: true` when a global file changes: `pyproject.toml`, `uv.lock`, a `conftest.py`, `Makefile`, `devkit.toml`, `.github/**`, `web/package.json`, `web/pnpm-lock.yaml`, `web/playwright.config.ts`, a `vitest.config.ts`.
- An unknown path or an error in the selector also gives `full: true`.
- Lints, `mypy`, `regcheck`, `pii-scan` and `gitleaks` always run in full.

## Evals

- CI and the git hooks run no eval and no `eval`-marked test.
- The local commands are `make eval`, `make eval-check`, `make bench`, `make probe` and `make test-model`.
- A change in `eval/` selects no CI test. The plan prints "run `make eval-check` locally".
