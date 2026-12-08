---
description: "The decision that each feature is a top-level package under src, with its tests, docs and assets. Imports go from the boundary to the core."
tags: [adr, docs]
timestamp: 2026-12-08T15:31:44Z
---

# ADR 0003: one top-level package per feature

**Bottom line:** each feature is a top-level Python package in its own folder under `src/`. The tests, the docs and the assets of the feature are in the same folder. Each feature is in the core or at the boundary. An import goes only from the boundary to the core. `make lint-layers` stops a change that breaks the import direction.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-08, changed 2026-12-14: core, boundary and import gate |
| Requirement | None. The layout does not change the behaviour of the product |
| Source | `pyproject.toml`, `src/AGENTS.md`, `Makefile`, `src/pipeline/tests/test_architecture.py` |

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
- `pipeline` is the composition root. It joins the features, and only the entry points `cli` and `api` import it.

### Core and boundary

The features will use ports and adapters inside their folders (architecture decision record (ADR) [0008](0008-ports-and-fakes.md)). No feature moves to a layer folder such as `domain/` or `infrastructure/`.

| Part | Features and modules | Rule |
|---|---|---|
| Core | `kernel`, `privacy`, `rules`, `validate`, `merge`, `extract`, `bundle.model` | Takes values and gives values. Does no file, environment, clock or network access |
| Composition root | `pipeline` | Joins the core and the adapters for one check |
| Boundary | `cli`, `api`, `gateway`, `audit`, `observe`, `config`, `bundle.adapter` | Reads files, the environment, the clock and the network. Gives values to the core |

- An import goes from the boundary to the core, or from `pipeline` to any feature.
- The core can import 2 boundary modules: `gateway.door`, which owns the model port, and `config.schema`, which holds the closed schemas.
- The core never imports `cli`, `api`, `pipeline` or `gateway.clients`.
- The core imports `config.schema` directly, and never the `config` package. `config.loader` and `config.files` are on the forbidden list ([ADR 0011](0011-configuration.md)). A test module of the core can import `config`, so a test can load a file.
- Only `cli` and `api` import `pipeline`. No feature imports `cli` or `api`.
- `kernel` imports no feature. It holds only the types that each feature needs: the clock port, the codes and the end states.

## Consequences

- **Generic package names.** Names such as `config`, `rules` and `audit` share one namespace with the installed dependencies. A dependency with the same top-level name clashes with a feature, so check the names of each new dependency.
- **Assets load relative to their module.** `src/extract/step.py` and `src/rules/checklist.py` find the prompt and the checklist in the folder of the module. A test changes the current folder and still finds them.
- **The models file loads relative to the current folder.** `src/config/loader.py` reads `models.yaml` from the current folder, and the audit line goes to `out/audit.jsonl` there. Run the command from the repo root, or give `--models` and `--audit`.
- **The gate checks the layout.** `make lint-structure` finds a feature folder without an `AGENTS.md`.
- **A new feature has a side.** A new feature folder gets a row in the core and boundary table of this record and in `src/AGENTS.md`, in the same change.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| Each feature is a top-level package | `src/pipeline/tests/test_packages.py` in `make test` | A feature is a sub-package |
| Each feature folder has its docs | `make lint-structure` | A feature folder has no `AGENTS.md` or no `TODO.md` |
| The import direction | `make lint-layers`, the `import-linter` contracts in `pyproject.toml` | The core imports the boundary or `pipeline`, a feature other than `cli` or `api` imports `pipeline`, or a feature imports `cli` or `api` |

**Reviewer checks:** the reviewer checks that a new feature has its row in the core and boundary table. No gate can decide the side of a new feature.
