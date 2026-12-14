---
description: "Open items of config."
tags: [todo, config]
timestamp: 2026-12-08T19:52:52Z
---

# TODO: config

**Bottom line:** 5 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Resolve the models file path from the repo, not from the current folder | `MODELS_PATH = Path("models.yaml")` in `src/config/loader.py`; the command works only from the repo root | owner |
| Confirm the owner of the model choice (O-4) | `models.yaml` version 1 named the role `tech lead` as owner, as an assumption. Version 2 has no roles, so this item holds the open question now | owner |
| Teach the kit AI inventory to read `models.yaml` version 2 | `devkit_regcheck.ai_inventory` reads `roles` and `chains`. Since ADR 0007 it lists 0 models in `docs/ai-inventory.md`. The fix is in the kit repo `agentic-dev-kit` | owner |
| Decide the digest source of the `openai_compatible` route | `model_digest` in `src/gateway/clients.py` gives no digest for this kind, because its `/models` list has no build field. Thus the AI Gateway route stops with `model_not_evaluated` (ADR 0018) | owner |
| Run the eval again for each OpenRouter model | The OpenRouter records in `models.yaml` have no `digest`. Each OpenRouter model stops with `model_not_evaluated` until a `make eval` run writes its digest | owner |
