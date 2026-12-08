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
| `schema.py` | Closed pydantic schemas: `ModelsFile`, `Route`, `ModelEntry`, `Role` and `Checklist` |
| `loader.py` | `load_models`, `load_checklist`, `ModelsConfig` and `ConfigError` |

- **Rules:** a `ConfigError` has a code and field places. It never holds a file value.
- **Rules:** `MODELS_PATH` is `models.yaml` relative to the current folder. Run the command from the repo root.
- **Run:** `uv run pytest src/config/tests -q`: loads the repo models file and bad files.
- **Tests:** `src/config/tests/test_config.py`: closed schemas, links between roles, models and routes, error codes.
- **Docs:** `spec/04-models.md`, `spec/02-decisions.md`.
