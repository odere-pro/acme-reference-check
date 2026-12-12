---
description: "How to change the model to a local or an OpenRouter model, and how the fallback chain works."
tags: [models, runbook]
timestamp: 2026-12-10T01:59:58Z
---

# Guide: change the model and use the fallback

**Bottom line:** the code names no model. `models.yaml` gives the model of each role and each fallback chain. Change the model in that file, then run `make eval` again. The default is one local model, then the rules-only result. A chain with OpenRouter steps runs from the CLI only, on synthetic data only.

## How the app picks a model

1. The CLI and the API read `models.yaml`. The CLI option `--models` gives another file.
2. Without a chain, the check uses `roles.extract.primary`. The default is `local/gemma4:e4b-mlx` on Ollama.
3. With a chain, the check uses `roles.extract.chains.<name>.models`, in order.
4. Before the first check, the app checks that the chain exists and that each route key is set. A fault stops the start with `bad_config` or `key_missing`.

| How to choose | CLI | API |
|---|---|---|
| Default (primary model) | No option | No variable |
| Chain `1` or `2` | `--chain 1`, or `REFGAP_CHAIN=1` | `REFGAP_CHAIN=1` |
| Another models file | `--models path/to/models.yaml` | No option. The API reads `models.yaml` |

- The API refuses to start when a model of its chain is not local (`remote_route_refused`). The API is for tests on this computer, with the local model only (architecture decision record (ADR) 0004).
- The CLI option `--chain` wins over `REFGAP_CHAIN`.

## Use another local model

1. Pull the model:

   ```bash
   ollama pull qwen3.5:4b
   ```

2. If the model is not in `models.yaml`, add an entry under `models` with `route: local`, the `id` and the full `heritage` block.
3. Set `roles.extract.primary` to the model name, for example `local/qwen3.5:4b`.
4. Run the check:

   ```bash
   uv run refgap check data/synthetic/bundle-08.json
   ```

5. Read `versions.model` in the output. It names the model that answered.

## Use an OpenRouter model

Do not send real patient data to OpenRouter. The OpenRouter route is for the eval on synthetic data only. Production uses the AI Gateway route in `models.production.yaml`.

1. Set the variable that `routes.openrouter.key_env` names (`ROUTER_API_KEY`) in your `.env` file, from your secret store. Git ignores `.env`. Do not write the key in a tracked file.
2. Run a chain that starts with OpenRouter models:

   ```bash
   uv run refgap check data/synthetic/bundle-08.json --chain 1
   ```

3. To try one OpenRouter model alone, add a chain with that one model to `roles.extract.chains` in a copy of `models.yaml`. Then give the copy with `--models`.

- Each OpenRouter model keeps zero data retention, `data_collection: deny` and one pinned provider.
- Without the key, the check stops with `{"error_code": "key_missing"}` and exit code 2. It never uses a default key.

## How the fallback works

Each step of a chain answers in turn. The next step starts when the current step has 1 of 3 faults:

| Fault | Code | Example |
|---|---|---|
| Error | `model_error` | The host is down, the key is wrong, the route refuses the call |
| Time-out | `time_out` | The step passes its switch time from `switch_after_s` |
| Bad schema | `bad_schema` | The answer does not match the closed output schema |

| Chain | Step 1 (switch time) | Step 2 (switch time) | Step 3 | Last |
|---|---|---|---|---|
| Default | `local/gemma4:e4b-mlx` (10 s) | – | – | Rules only, `degraded: true` |
| `1` | `openrouter/deepseek-v4-flash` (4 s) | `openrouter/gemma-4-26b-a4b-parasail` (3 s) | `local/gemma4:e4b-mlx` | Rules only, `degraded: true` |
| `2` | `openrouter/gemma-4-26b-a4b-parasail` (3 s) | `openrouter/mistral-small-3.2-24b` (3 s) | `local/gemma4:e4b-mlx` | Rules only, `degraded: true` |

- One limit of 10 s covers the whole check (ADR 0002). The last step gets the time that is left.
- Without a chain, a bad schema gets 2 retries on the same model.
- A refusal does not start the next step. `pii_refused` and `host_refused` stop the model call at once.
- When each step fails, the check gives the rules-only result with `degraded: true`. It never blocks the send.

## See which model answered

| Where | What it shows |
|---|---|
| Output `versions.model` | The model that answered, or `none` for the rules-only result |
| Audit line `model`, `route`, `result` | The same model, and the fault code of a degraded check |
| Log event `model_switch` | Each switch, with `from_model`, `to_model` and `reason` |
| Log event `model_call` | Each step, with its time in `ms` and its `outcome` |

```bash
REFGAP_LOG_LEVEL=info uv run refgap check data/synthetic/bundle-08.json --chain 1
```

## After each model change

1. Run `make eval`. A model or route change needs a new eval run (red line CL-9 in [spec/03-regulations.md](../spec/03-regulations.md)).
2. `make check` fails until the eval runs again, because the eval code hash covers `models.yaml`.
3. Keep the `heritage` fields of each model.
4. Update [spec/04-models.md](../spec/04-models.md) when the default or a chain changes.
