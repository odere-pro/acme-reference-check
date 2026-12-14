---
description: "The decision that the entry points read the environment once, load each configuration file once and resolve the model selection in one function."
tags: [adr, docs]
timestamp: 2026-12-14T00:40:59Z
---

# ADR 0011: configuration at the boundary

**Bottom line:** only `cli` and `api` will read the environment, through `config.Settings.from_env()`. Each configuration file loads at the start. `Deps` holds no paths. `config.resolve()` holds the precedence of the model selection, and `preflight` calls one `validate_run()`.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14, changed 2026-12-14: `from_env(env)`, the `_API_KEY` suffix, and a separate card for the import gate. Accepted 2026-12-14 with the precedence table test |
| Requirement | R-M10 |
| Source | `src/config/loader.py`, `src/pipeline/wiring.py`, `src/api/app.py`, `src/cli/main.py`, `src/audit/line.py`, `src/observe/log.py`, `src/observe/trace.py`, `src/gateway/clients.py` |

## Context

- 6 modules read the environment: `audit/line.py`, `observe/log.py`, `observe/trace.py`, `pipeline/wiring.py`, `gateway/clients.py` and `config/loader.py`.
- `models.yaml` loads at the start, again in `preflight` and again in each check, because `check()` calls `load_models`.
- `api/app.py` copies `models.yaml` to a temporary folder, so that a change to the file cannot change a running server.
- The rule "CLI option, then variable, then the default model of the route" is in 3 places.
- The start checks are in 4 places: the schema, `_check_links`, `select_model` and `require_eval`.

## Options

1. **Keep the current reads.** Each feature reads its own variable.
2. **Layered configuration files with overlays for each environment.** One file overrides a different file.
3. **One configuration boundary.** The entry point reads the environment and the files one time and gives values to the features.

## Decision

Option 3. The code will obey these rules:

- `config/settings.py` holds `Settings.from_env(env)`. It is a frozen dataclass. It holds the route, the model, the log level, the trace mode, the audit key and the keys of the routes.
- The name of a route key ends with `_API_KEY`. The schema of `Route` checks it. `Settings` thus collects the route keys without the models file. The audit key thus stays the first check of the start, as before.
- `Settings` holds the raw values. The feature that uses a value checks it, such as `audit_key()`, `setup_logging()` and `setup_tracing()`. The codes and the exit codes thus do not change.
- A secret field has `repr=False`. A missing key stops the start with a code. A key has no default value.
- `cli` and `api` call `Settings.from_env()` one time. Each other feature gets values.
- `models.yaml`, the checklist and the prompt load one time, at the start. `Deps` holds the 3 loaded values.
- `cli`, `api` and the eval task load the 3 files and give the values to `Deps`.
- `pipeline.run_check(bundle, deps)` stays. It reads the bundle of one check, and that bundle is the input, not configuration.
- `config.resolve(config, settings, provider, model) -> RunConfig` is the only place of the precedence: CLI option, then variable, then the default model of the route. `Deps` holds the `RunConfig`.
- `preflight` calls one `validate_run(config, run, keys, prompt)`. It reuses `select_model` for the key check and `require_eval`. `load_models` already runs `_check_links`.
- Each environment has one models file, such as `models.yaml` or `models.production.yaml`. The repo will not use overlays, a reload while the server runs, or a configuration server.
- The regcheck anchor `config:load_models` stays.

## Consequences

- A check does no file access. The temporary copy in `api/app.py` goes away.
- One file lists each variable that the app reads.
- One table test covers the precedence.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| Only the entry points read the environment | `test_architecture.py` in `make test` | `os.environ` or `os.getenv` occurs outside `cli` and `api` |
| `Deps` holds values | `test_architecture.py` in `make test` | A field of `Deps` has the type `Path` |
| The core does no file access | `make lint-layers` | A core module imports `config.loader` |
| The precedence | A table test of `resolve()` in `make test` | One row of the precedence gives a different model |
| A key has no default | A test in `make test` | A route with an empty key does not stop the start |

The settings card added the environment gate and the key name rule. The load-once card added the `Deps` gate. The core files card moved `load_rules` and `load_prompt` to `config/files.py`, and `ModelsConfig` to `config.schema`. It added `config.loader` and `config.files` to the forbidden list of architecture decision record (ADR) 0003. `config/__init__.py` does not import `config.files`, because `config.files` imports the core. The precedence card added the table test, in `src/config/tests/test_resolve.py`.

**Reviewer checks:** the reviewer checks that a new variable is a field of `Settings` and that the variable is in `docs/guide-models.md`.
