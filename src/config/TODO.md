---
description: "Open items of the configuration package."
tags: [todo, config]
timestamp: 2026-12-08T19:52:52Z
---

# TODO: config

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Resolve the models file path from the repo, not from the current folder | `MODELS_PATH = Path("models.yaml")` in `src/config/loader.py`; the command works only from the repo root | owner |
| Run the eval again for each OpenRouter model | The OpenRouter records in `models.yaml` have no `digest`. Each OpenRouter model stops with `model_not_evaluated` until a `make eval` run writes its digest | owner |
