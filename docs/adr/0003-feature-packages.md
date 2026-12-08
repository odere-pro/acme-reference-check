---
description: "The decision that each feature is a top-level package under src, with its tests, docs and assets beside the code."
tags: [adr, docs]
timestamp: 2026-12-08T15:31:44Z
---

# ADR 0003: one top-level package per feature

**Bottom line:** each feature is a top-level Python package in its own folder under `src/`. The tests, the docs and the assets of the feature are in the same folder.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-08 |
| Requirement | None. The layout does not change the behaviour of the product |
| Source | The final decisions of [stage-04.md](../stage-prompts/stage-04.md), `pyproject.toml`, `src/AGENTS.md` |

## Context

The check has 11 features, from `bundle` to `pipeline`. A feature has code, tests and assets, such as a prompt or a checklist. If the tests and the assets are in root folders, one feature is in 3 or 4 places. Then one change touches all of them.

## Options

1. **One package.** The features are sub-packages of one package, `refgap`. The tests and the assets are in the root folders `tests`, `prompts` and `rules`. A feature is in many places.
2. **One top-level package per feature, with tests and assets beside the code.** A feature is one folder. The import names are short, for example `from gateway import Gateway`.
3. **One top-level package per feature, with a root tests folder.** The code of a feature is in one folder, but its tests are in another place.

## Decision

Option 2.

- Each folder under `src/` is a top-level package. `pyproject.toml` lists each folder in `packages` of the wheel target.
- The command is `refgap check <bundle>`. `pyproject.toml` maps `refgap` to `cli.main:main`.
- The feature `bundle` reads one FHIR bundle into one `Referral`.
- The tests of a feature are in its `tests` folder, for example `src/gateway/tests/`. The prompt is in `src/extract/prompts/`, and the checklist is in `src/rules/checklists/`.
- Each feature folder holds its docs in an `AGENTS.md` file.
- `pipeline` is the composition root. It joins the features, and only `cli` imports it.

## Consequences

- **Generic package names.** Names such as `config`, `rules` and `audit` share one namespace with the installed dependencies. A dependency with the same top-level name clashes with a feature, so check the names of each new dependency.
- **Assets load relative to their module.** `src/extract/step.py` and `src/rules/checklist.py` find the prompt and the checklist in the folder of the module. A test changes the current folder and still finds them.
- **The models file loads relative to the current folder.** `src/config/loader.py` reads `models.yaml` from the current folder, and the audit line goes to `out/audit.jsonl` there. Run the command from the repo root, or give `--models` and `--audit`.
- **The gate checks the layout.** `make lint-structure` finds a feature folder without an `AGENTS.md`.
