---
description: "Loaders and closed schemas of the models file and the checklist."
tags: [agents, config]
timestamp: 2026-12-08T19:50:36Z
---

# config

**Bottom line:** `config` loads `models.yaml` and a checklist with closed schemas. An unknown field fails. The code names no model.

## Why

Model names and hosts live in one file, so a model change needs no code change. It serves R-M2 and the host list of the gateway.

## How

| File | What it holds |
|---|---|
| `schema.py` | Closed pydantic schemas: `ModelsFile`, `Route` and `ModelEntry`. The checklist schema is in `src/rules/schema.py` |
| `loader.py` | `load_models`, `pick_model`, `select_model`, `load_checklist`, `ModelsConfig` and `ConfigError` |
| `files.py` | `load_rules` and `load_prompt`. Only the entry points and the eval task call them. `__init__.py` does not import this file, because it imports the core |
| `settings.py` | `Settings`, the one reader of the environment, and the names of the variables |

- **Rules:** a `ConfigError` has a code and field places. It never holds a file value.
- **Environment:** only `cli` and `api` call `Settings.from_env()`. Each other feature gets values, not the environment. A secret field of `Settings` does not show in `repr`. The name of a route key ends with `_API_KEY` (architecture decision record (ADR) [0011](../../docs/adr/0011-configuration.md)).
- **Model selection:** `resolve` gives the `RunConfig` of a run: a CLI option wins over its variable, and the route default comes last. `validate_run` checks the route key and the eval record. `select_model` gives the one model of a run. The route is `REFGAP_PROVIDER`, else `local`. The model is `REFGAP_MODEL`, else the `default_model` of the route.
- **Start faults:** an unknown route or an unlisted model gives `bad_config`. A route without a default model and no model gives `model_missing`. An empty route key gives `key_missing`. `pick_model` does the same without the key check.
- **Client pair:** a route with only one of `client_cert` and `client_key` gives `bad_config`. A path to a file that does not exist also gives `bad_config`, with the field place, such as `routes.ai_gateway.client_cert`. The error never holds the path. A relative path starts at the working folder of the process, not at the folder of the models file.
- **Eval gate and fallback:** `require_eval` stops a model on a route that is not `ollama` with `model_not_evaluated`. The model needs `eval.result: pass` on the current prompt version, and `eval.model` must be its id. The production model of `models.production.yaml` has no record, so it does not start before an eval run. `fallback_model` gives the local default model for a model on another route, else none. `attempts` gives the chain of a run: each model in order with its time budget ([ADR 0007](../../docs/adr/0007-model-choice-and-local-fallback.md)).
- **Eval digest:** `eval.digest` must be equal to the digest of the build that the route serves now ([ADR 0018](../../docs/adr/0018-eval-bound-to-model-build.md)). `validate_run` asks the `DigestSource` of the run for that digest. No digest stops the start. The OpenRouter records in `models.yaml` have no digest yet, so each OpenRouter model stops until a new eval run.
- **Rules:** the closed `resilience:` block of `models.yaml` gives `ModelsConfig.resilience`. The function `retry_policy(config)` in `loader.py` builds a `resilience.RetryPolicy` from it with `from_mapping`, and `load_models` calls it once to check the values. A bad value gives `bad_config` with the field place `resilience.retry`. The function `limit_policy(config)` builds a `resilience.LimitPolicy` from the optional `limit` part. When the part is not there, the limit is 8 threads. A bad value gives `bad_config` with the field place `resilience.limit`.
- **Rules:** `MODELS_PATH` is `models.yaml` in the repo root, found from the place of `src/config/loader.py`. The command works from each folder.
- **Run:** `uv run pytest src/config/tests -q`: loads the repo models file and bad files.
- **Tests:** `src/config/tests/test_config.py`: closed schemas, links between routes and models, the model selection, error codes.
- **Docs:** `spec/04-models.md`, `spec/02-decisions.md`.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `files.py` | `load_rules` | Load and schema-check the checklist. A bad file gives the code `bad_checklist`. |
| `loader.py` | module | A config error gives a code and field places. It never gives a file value. |
| `loader.py` | `pick_model` | A run uses one listed model of one route. A route without a default model needs an explicit model. |
| `loader.py` | `select_model` | A route with a key name needs that key in the environment before the start. No default key. |
| `loader.py` | `require_eval` | A model on a route that is not `ollama` runs only after that model id passed the eval with the prompt version of this code, on the build that the route serves now. |
| `loader.py` | `resolve` | A CLI option wins over its variable. Without a model, the run uses the default model of the route. |
| `loader.py` | `fallback_model` | A model on another route falls back to the default model of the local route, when the file has one. |
| `loader.py` | `attempts` | A remote model gets 60 % of the limit. The local default model then gets the rest of the limit. |
| `schema.py` | module | A schema is closed. An unknown field fails. |
| `schema.py` | `ModelsFile` | A route name and a model name go into the audit line and the log, so each one is a plain token. |
| `schema.py` | `ModelsConfig` | The loaded config is read-only. The routes, the models, the provider settings and the model settings are read-only mappings, because the API keeps one config for the life of the process. |
