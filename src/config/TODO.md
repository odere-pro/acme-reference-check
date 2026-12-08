---
description: "Open items of config."
tags: [todo, config]
timestamp: 2026-12-08T19:52:52Z
---

# TODO: config

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Resolve the models file path from the repo, not from the current folder | `MODELS_PATH = Path("models.yaml")` in `src/config/loader.py`; the command works only from the repo root | owner |
| Use or remove the `defaults` block of `models.yaml` | `load_models` in `src/config/loader.py` loads `defaults` into `ModelsConfig`. No code reads it. `AGENTS.md` does not say this | owner |
