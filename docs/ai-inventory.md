# AI inventory

**Bottom line:** the code has 2 model chain(s) in 1 role(s) and 0 gateway call site(s).

Source: the models file and a scan of app code.
Refresh with `python -m devkit_regcheck.ai_inventory --write`.

## Chains

| Role | Chain | Models | Routes | Weights | Data class | Owner |
|---|---|---|---|---|---|---|
| extract | 1 | openrouter/deepseek-v4-flash > openrouter/gemma-4-26b-a4b-parasail > local/gemma4:e4b-mlx | openrouter > openrouter > local | open > open > open | cloud zdr > cloud zdr > local | tech lead |
| extract | 2 | openrouter/gemma-4-26b-a4b-parasail > openrouter/mistral-small-3.2-24b > local/gemma4:e4b-mlx | openrouter > openrouter > local | open > open > open | cloud zdr > cloud zdr > local | tech lead |

Each owner is a role name, not a person.

## Gateway call sites

| File | Function | Role |
|---|---|---|
