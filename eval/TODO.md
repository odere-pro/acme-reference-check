---
description: "Open items of eval."
tags: [todo, eval]
timestamp: 2026-12-08T20:57:14Z
---

# TODO: eval

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Evaluate the OpenRouter models on `extract@v2` | The 3 OpenRouter models of `models.yaml` have eval records on `extract@v1` only. The code loads `extract@v2`, so `require_eval` stops each of them with `model_not_evaluated`. The records also have no `digest`. A new `make eval` run with the router key writes both | owner |
