---
description: "How to pick the model of a run, local or OpenRouter, and what happens when the model fails."
tags: [models, runbook]
timestamp: 2026-12-10T01:59:58Z
---

# Guide: pick the model of a run

**Bottom line:** `REFGAP_PROVIDER` picks the route and `REFGAP_MODEL` picks the model. Without them, the run uses `local/gemma4:e4b-mlx` on Ollama. An OpenRouter model runs only when it passed the eval, from the CLI only, on synthetic data only. When the OpenRouter model fails, the local default model answers. When the local model fails, the check gives the rules-only result.

## How the app picks a model

1. The CLI and the API read `models.yaml`. The CLI option `--models` gives another file.
2. The route comes from `--provider`, else from `REFGAP_PROVIDER`, else it is `local`.
3. The model comes from `--model`, else from `REFGAP_MODEL`, else from the `default_model` of the route.
4. Before the first check, the start check (`preflight`) examines the choice. See [Start checks](#start-checks).

| Variable | CLI option | Value when empty |
|---|---|---|
| `REFGAP_PROVIDER` | `--provider` | `local` |
| `REFGAP_MODEL` | `--model` | The `default_model` of the route |

- A CLI option wins over its variable.
- The name of a route key in `key_env` must end with `_API_KEY`, such as `ROUTER_API_KEY`. A different name gives `bad_config`.
- `src/config/settings.py` lists each variable that the app reads.
- Route `local` has `default_model: local/gemma4:e4b-mlx`. Route `openrouter` has no default model.
- The API reads the 2 variables. It has no CLI option.
- The API refuses to start when the model is not local (`remote_route_refused`). The API is for tests on this computer, with a local model only (architecture decision record (ADR) 0004).
- [ADR 0007](adr/0007-model-choice-and-local-fallback.md) records the decision for the model choice and the local fallback.

## Start checks

The start check stops the start at the first fault, in this order. Each stop gives exit code 2 and an audit line with its code.

| Order | Fault | Code |
|---|---|---|
| 1 | The route is not in the models file | `bad_config` |
| 2 | No model is given, and the route has no `default_model` | `model_missing` |
| 3 | The model is not in the models file, or it is on another route | `bad_config` |
| 4 | The route has `key_env`, and that key is empty | `key_missing` |
| 5 | A model on a route that is not `ollama` has no `eval` record with `result: pass` on the prompt version of the code (`extract@v1`), or its record names another model id | `model_not_evaluated` |

- OpenRouter has no default model. Thus OpenRouter always needs `REFGAP_MODEL` or `--model`.
- The app never uses a default key.
- A local model needs no eval record to start. Run the eval before you make it the default.

## Use another local model

1. Pull the model. Replace `<tag>` with the Ollama tag of the model:

   ```bash
   ollama pull <tag>
   ```

2. If the model is not in `models.yaml`, add an entry under `models` with `route: local`, the `id` and the full `heritage` block.
3. Run the check with the model:

   ```bash
   uv run refgap check data/synthetic/bundle-08.json --model local/<tag>
   ```

4. Read `versions.model` in the output. It names the model that answered.
5. To change the default for each run, set `routes.local.default_model` in `models.yaml`.

## Use an OpenRouter model

Do not send real patient data to OpenRouter. The OpenRouter route is for the eval on synthetic data only. Production uses the AI Gateway route in `models.production.yaml`.

1. Set the variable that `routes.openrouter.key_env` names (`ROUTER_API_KEY`) in your `.env` file, from your secret store. Git ignores `.env`. Do not write the key in a tracked file.
2. Run the check with an OpenRouter model of `models.yaml`:

   ```bash
   uv run refgap check data/synthetic/bundle-08.json --provider openrouter --model openrouter/gemini-3.8-flash
   ```

- `models.yaml` lists 3 OpenRouter models that passed the eval: `openrouter/gpt-6.2-sol`, `openrouter/gemini-3.8-flash` and `openrouter/gemini-4-neon`. The 3 models have closed weights. Use them with synthetic data only.
- Each OpenRouter model keeps zero data retention, `data_collection: deny` and one pinned provider.
- Without the model, the check stops with `{"error_code": "model_missing"}` and exit code 2.
- Without the key, the check stops with `{"error_code": "key_missing"}` and exit code 2.
- Without an `eval` record with `result: pass` on `extract@v1`, the check stops with `{"error_code": "model_not_evaluated"}` and exit code 2.
- Warm the local model first. The local fallback model has 4 s or more, and a cold local call takes about 8 s.

## Use the production route

1. Use `models.production.yaml`. It has one route, `ai_gateway`, with a `default_model`.
2. Set `REFGAP_PROVIDER=ai_gateway`.
3. Set `AI_GATEWAY_API_KEY` from your secret store.

## When the model fails

Two values control the time. The model step has a hard limit of 10 s, retries and the fallback included. The target for a warm check is 2 s at the 95th percentile (p95). On 2026-12-13 the warm local call took 1.8 s at p95 (`eval/RESULTS.md`). [ADR 0002](adr/0002-model-time-limit-10s.md) records the 2 values.

The model has 1 of 4 faults:

| Fault | Code | Example |
|---|---|---|
| Error | `model_error` | The host is down, the key is wrong, the route refuses the call |
| Time-out | `time_out` | The call passes its part of the time limit: 6 s for an OpenRouter model, the rest of the 10 s for the local model |
| Bad schema | `bad_schema` | The answer does not match the closed output schema after 2 retries on the same model |
| Open breaker | `circuit_open` | The API got 3 errors or time-outs from the model in a row, so it skips the model for 30 s. Then 1 trial call runs |
| Busy | `model_busy` | The API has 8 model calls in progress, the cap in the `limit` part of `models.yaml`. A late call keeps its place until it ends |

What happens after a fault:

| Model of the run | After a fault |
|---|---|
| An OpenRouter model | The local default model answers in the rest of the 10 s. The log event `model_fallback` gives `from_model`, `to_model` and `reason` |
| The local model, or the local fallback model | The check gives the rules-only result with `degraded: true` |

- An OpenRouter model gets 6 s, 60 % of the 10 s. The local fallback model gets the rest, 4 s or more.
- A refusal stops the model step at once, with no fallback. The refusal codes are `pii_refused` and `host_refused`.
- A local run has no fallback model.
- The rules-only result never blocks the send.
- A masked referral text of more than 8,000 characters (`MAX_TEXT_CHARS` in `src/pipeline/wiring.py`) gets no model call. The check gives the rules-only result with `degraded: true` and `result=text_too_long`.

## Turn the model step off

`REFGAP_MODEL_OFF=1` turns the model step off. The CLI and the API read it at start. Then each check makes no model call and gives the rules-only result with `degraded: true`. The audit line has `route=rules_only` and `result=model_off`.

- The values `1`, `true`, `on` and `yes` turn the flag on. Another value or no value keeps the model step on.
- Use the flag after a failed daily probe or an eval FAIL of a new model version. Also use it when the model host stays down.
- A change of the flag needs a restart, not a new release.

## See which model answered

| Where | What it shows |
|---|---|
| Output `versions.model` | The model that answered, or `none` for the rules-only result. After a fallback, this is the local model |
| Audit line `model`, `route`, `result` | The same model, and the fault code of a degraded check |
| Log event `app_start` | The `provider`, the `model` and the `fallback` model of the run. A local run has `fallback: none` |
| Log event `model_fallback` | The change to the local model: `from_model`, `to_model` and `reason` |
| Log event `model_call` | Each call, with its time in `ms` and its `outcome` |

```bash
REFGAP_LOG_LEVEL=info uv run refgap check data/synthetic/bundle-08.json
```

## After each model change

1. Run `make eval`. A model or route change needs a new eval run (red line CL-9 in [spec/03-regulations.md](../spec/03-regulations.md)).
2. `make check` fails until the eval runs again, because the eval code hash covers `models.yaml`.
3. Keep the `heritage` fields of each model.
4. Add the `eval` record (`result`, `prompt`, `source`) of each new OpenRouter model. A new prompt version stops each OpenRouter model until a new eval run passes.
5. Update [spec/04-models.md](../spec/04-models.md) when a `default_model` changes.
