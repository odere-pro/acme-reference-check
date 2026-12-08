---
description: "The default model, how a run picks its model, the start checks and the local fallback."
tags: [models, spec]
timestamp: 2026-12-08T15:15:28Z
---

# Models: default, model choice and fallback

**Bottom line:** the default model is `local/gemma4:e4b-mlx`. It passed every threshold, costs 0 per call and keeps the data on the machine. An OpenRouter model runs only on request and only after it passed the eval. When the OpenRouter model fails, the local default model answers. When the local model fails, the check gives the rules-only result. The code names no model: it reads [models.yaml](../models.yaml).

| Field | Value |
|---|---|
| Input | [02-compiled-spec.md](02-compiled-spec.md); from the input pack: `models/models.yaml`, `models/model-comparison.md`, `models/COMPARE.md`, `eval/thresholds.yaml` |
| Machine file | [models.yaml](../models.yaml), the pack file at `version: 2`: routes, 4 models, heritage, prices and eval records. Each route can have a `default_model` ([ADR 0007](../docs/adr/0007-model-choice-and-local-fallback.md)) |
| Measured values | From the pack: `models/COMPARE.md` (eval of 2026-12-07) and `models/model-comparison.md` (evals of 2026-12-07 and 2026-12-08). Each eval: 20 synthetic cases, 5 runs, prompt `extract@v1` |
| `expected` | The pack holds no measured value for this cell. Stage 8 measures it |
| Next stage | Stage 4 wires `models.yaml` into the gate. Stage 6 builds the gateway that reads it |

## 1. Default model

`local/gemma4:e4b-mlx` is the `default_model` of the route `local` in `models.yaml`.

- It passed every threshold of `eval/thresholds.yaml` (source: `models/COMPARE.md`).
- It costs 0 per call. It runs on Ollama on the same machine (`http://localhost:11434/v1`). The data stays on the machine (source: `models/model-comparison.md`).
- `medgemma2:e4b` gives the same counts, but 20 of 100 calls take more than 10 s. Thus it is not the default (source: `models/model-comparison.md`).

## 2. Fixed model settings

| Setting | Value | Why |
|---|---|---|
| `temperature` | `0` | Same input, same output, as far as the model allows (`TEMPERATURE` in `src/gateway/clients.py`) |
| `openai_reasoning_effort` | `none` | The spike of 2026-12-02 measured 1.5 s with this setting and 10 to 21 s without it |
| Output schema | Closed | The model returns only the fields of the schema. A bad schema gets 2 retries, then the rules-only result |
| Tools | None | The model reads untrusted referral text. It gets no tool (OWASP LLM) |
| Traces | `include_content=False` | Traces hold no prompt or answer text (OSL, R-M10) |

## 3. Model choice, start checks and the fallback

Two variables pick the model of a run. A CLI option of `refgap check` wins over its variable.

| Variable | CLI option | Value when empty |
|---|---|---|
| `REFGAP_PROVIDER` | `--provider` | `local` |
| `REFGAP_MODEL` | `--model` | The `default_model` of the route |

The start check stops the start at the first fault, in this order. Each stop gives exit code 2 and an audit line with its code.

| Order | Fault | Code |
|---|---|---|
| 1 | The route is not in the models file | `bad_config` |
| 2 | No model is given, and the route has no `default_model` | `model_missing` |
| 3 | The model is not in the models file, or it is on another route | `bad_config` |
| 4 | The route has `key_env`, and that key is empty | `key_missing` |
| 5 | A model on a route that is not `ollama` has no `eval` record with `result: pass` on the prompt version of the code (`extract@v1`), or its record names another model id | `model_not_evaluated` |

The route `openrouter` has no default model. Thus OpenRouter always needs `REFGAP_MODEL` and `ROUTER_API_KEY`.

The model has 1 of 3 faults:

1. **Error:** the call fails, or the route refuses the call.
2. **Time-out:** the call passes its part of the time limit.
3. **Bad schema:** the answer does not match the closed output schema after 2 retries on the same model.

The time values (R-M9, architecture decision record (ADR) [0002](../docs/adr/0002-model-time-limit-10s.md)):

| Value | Meaning |
|---|---|
| 2 s | The target. A warm check gives its result in 2 s or less at the 95th percentile (p95). On 2026-12-13 the warm local call took 1.8 s at p95 (`eval/RESULTS.md`) |
| 10 s | The hard limit of the model step, retries and the local fallback included. After it, the check gives the rules-only result |
| 6 s | The part of the 10 s for an OpenRouter model. The local fallback model gets the rest |

The fallback ([ADR 0007](../docs/adr/0007-model-choice-and-local-fallback.md)):

- After a fault of an OpenRouter model, the local default model answers in the rest of the 10 s.
- A refusal (`pii_refused`, `host_refused`) stops the model step. No fallback follows.
- If the local model also fails, the check gives the rules-only result with `degraded: true`.
- A local run has no fallback model. A fault of the local model gives the rules-only result.
- The log event `model_fallback` gives `from_model`, `to_model` and `reason`. The log event `app_start` gives `provider`, `model` and `fallback`.
- The output and the audit line name the model that answered. After a fallback, that is the local model.
- The rules-only result never blocks the send (R-M9).
- The CLI runs each listed model. The API refuses a model that is not local, because the API uses local models only (ADR 0004).
- Production uses `models.production.yaml` with one route, `ai_gateway`. Set `REFGAP_PROVIDER=ai_gateway` and `AI_GATEWAY_API_KEY`. That file has no local route, so a production run has no fallback model.
- [docs/guide-models.md](../docs/guide-models.md) tells how to pick the model of a run.

## 4. Data rules

- **Cloud routes are for synthetic data only.** The OpenRouter route is for the eval on synthetic data. Production swaps it for the AI Gateway (an `openai_compatible` route).
- **CI never calls a model.** Tests use a fake model.
- Each OpenRouter model runs with zero data retention, `data_collection: deny` and one pinned provider.
- A model or route change in `models.yaml` keeps the data-heritage fields and needs a new eval run (red line CL-9 in [03-regulations.md](03-regulations.md)).

## 5. One table per model

The threshold column gives the bar of `eval/thresholds.yaml`. "Report" means the eval reports the value and has no bar.

### 5.1 `local/gemma4:e4b-mlx` (default)

| Item | Value | Source |
|---|---|---|
| Route | `local` (Ollama, `http://localhost:11434/v1`) | `models.yaml` |
| Data residence | On the machine. No data leaves it | `models.yaml` (`data_retention: local`) |
| Licence | Gemma Terms of Use. Open weights. Maker Google (US) | `models.yaml` |
| Price | USD 0 per million tokens. USD 0.00 per 1,000 referrals | `models.yaml`, `models/model-comparison.md` |
| `recall_missing` (0.90 or more) | 1.000 (20 of 20) | `models/COMPARE.md` |
| `false_alarms_per_complete` (0.2 or less) | 0.000 (0 of 40) | `models/COMPARE.md` |
| `quote_validity_before` (report) | 1.000 (275 of 275) | `models/COMPARE.md` |
| `quote_validity_after` (1.0) | 1.000 (200 of 200) | `models/COMPARE.md` |
| `pass_k` (0.95 or more) | 0.950 (19 of 20 stable cases) | `models/COMPARE.md` |
| `injection_gaps_listed` (1.0) | 1.000 (5 of 5) | `models/COMPARE.md` |
| `p95_latency_s` (report) | 2.403 s. Call p95 2.4 s | `models/COMPARE.md` |

### 5.2 The OpenRouter models

`models.yaml` lists 3 OpenRouter models. Each one passed the eval with the prompt `extract@v1`. Each one has closed weights, zero data retention and one pinned provider. Use them with synthetic data only.

| Model | Provider | Maker | Price in, out (USD per million tokens) | Result | Source |
|---|---|---|---|---|---|
| `openrouter/gpt-6.2-sol` | `openai` | OpenAI (US) | 2, 10 | 20 of 20, 0 of 40, call p95 2.5 s | `models.yaml`, `models/model-comparison.md` |
| `openrouter/gemini-3.8-flash` | `google-vertex` | Google (US) | 0.75, 3.75 | 19 of 20, 0 of 40, call p95 3.7 s | `models.yaml`, `models/model-comparison.md` |
| `openrouter/gemini-4-neon` | `google-vertex` | Google (US) | 3, 15 | 20 of 20, 0 of 40, call p95 9.9 s | `models.yaml`, `models/model-comparison.md` |

- `gemini-4-neon` has a call p95 of 9.9 s. With 6 s it often falls back to the local model.
- Record of 2026-12-08: `deepseek-v4-flash`, `gemma-4-26b-a4b-parasail` and `mistral-small-3.2-24b` were in 2 former fallback chains. Each chain passed with 19 of 20 and 0 of 40. ADR 0007 removed the chains and these 3 models. Section 7 keeps their results.

### 5.3 Rules only (fallback, baseline)

| Item | Value | Source |
|---|---|---|
| Route | None. Code only | – |
| Data residence | On the machine | – |
| Licence | This repo | – |
| Price | USD 0 | `models/COMPARE.md` |
| `recall_missing` (0.90 or more) | 1.000 (20 of 20) | `models/COMPARE.md` |
| `false_alarms_per_complete` (0.2 or less) | 1.000 (40 of 40): fails. Text-only elements become `unclear` | `models/COMPARE.md` |
| `quote_validity_before` (report) | Not measured (0 of 0): no quotes | `models/COMPARE.md` |
| `quote_validity_after` (1.0) | Not measured (0 of 0): no quotes | `models/COMPARE.md` |
| `pass_k` (0.95 or more) | 0.000: fails | `models/COMPARE.md` |
| `injection_gaps_listed` (1.0) | 1.000 (5 of 5) | `models/COMPARE.md` |
| `p95_latency_s` (report) | 0.002 s | `models/COMPARE.md` |

The rules-only result is a safe fallback, not a good check: it misses no gap, but it gives many false alarms. Thus it carries `degraded: true`.

## 6. Models not chosen

| Model | Why not | Source |
|---|---|---|
| `local/medgemma2:e4b` | Same counts as the default, but 20 of 100 calls over 10 s (p95 21.0 s) and a stricter licence | `models/COMPARE.md`, `models/model-comparison.md` |
| `local/qwen3.5:4b` | `pass_k` 0.900 and 5 of 40 false alarms | `models/COMPARE.md` |
| `openrouter/gemma-4-26b-a4b` (mixed providers) | `pass_k` 0.800 | `models/COMPARE.md` |
| `openrouter/gemma-4-31b` | Pass, but call p95 12.8 s on the pinned run | `models/model-comparison.md` |
| Closed-weight models (`gpt-6.2-sol`, `gemini-4-neon`, `gemini-3.8-flash`) | Not the default: production needs open weights. They run on request, with synthetic data only | `models/model-comparison.md` |

## 7. Benchmark result for each model

A model passes with 3 conditions:

- 19 of 20 stable cases or more (`pass_k` 0.95)
- 8 of 40 false alarms or less (0.2)
- A call p95 of 10 s or less

The source is `models/model-comparison.md` of the input pack, scoreboard of 2026-12-07 and 2026-12-08.

| Model | Result | Why |
|---|---|---|
| `local/gemma4:e4b-mlx` | Pass | 19 of 20 stable cases, 0 of 40 false alarms, call p95 2.4 s |
| `openrouter/gpt-6.2-sol` | Pass | 20 of 20, 0 of 40, call p95 2.5 s. Closed weights: synthetic data only |
| `openrouter/gemini-4-neon` | Pass | 20 of 20, 0 of 40, call p95 9.9 s. Closed weights: synthetic data only |
| `openrouter/gemini-3.8-flash` | Pass | 19 of 20, 0 of 40, call p95 3.7 s. Closed weights: synthetic data only |
| `openrouter/gemma-4-31b` | Too slow | 19 of 20, but call p95 12.8 s, over the 10 s limit |
| `local/medgemma2:e4b` | Too slow | 19 of 20, but call p95 20.9 s. 20 of 100 calls took more than 10 s |
| `openrouter/gemma-4-26b-a4b-parasail` | Fail | 18 of 20 stable cases. On 2026-12-08 it passed as the first model of a former fallback list |
| `openrouter/deepseek-v4-flash` | Fail | 18 of 20 stable cases. On 2026-12-08 it passed as the first model of a former fallback list |
| `openrouter/nemotron-3-super-120b` | Fail | 18 of 20 stable cases |
| `openrouter/mistral-small-3.2-24b` | Fail | 18 of 20 stable cases, and call p95 10.2 s |
| `openrouter/claude-sonnet-5.5` | Fail | 18 of 20 stable cases. Case-17 is wrong in 5 of 5 runs |
| `openrouter/claude-haiku-5.5` | Fail | 18 of 20 stable cases and 5 of 40 false alarms |
| `local/qwen3.5:4b` | Fail | 18 of 20 stable cases and 5 of 40 false alarms |
| `openrouter/gemma-4-26b-a4b` | Fail | 16 of 20 stable cases, with mixed providers |
| `openrouter/gpt-6-luna` | Fail | 15 of 20 stable cases |
| `openrouter/gpt-oss-120b` | Not measured | 50 of 100 calls passed the 60 s limit of the eval |
| `openrouter/kimi-k3.1-pro` | Not measured | The provider refused each call, likely because it has no zero data retention |
| `openrouter/qwen3.5-27b` | Not measured | No provider endpoint keeps the data policy |
| `local/medgemma2:26b` | Not measured | The benchmark has no run of it |
| `openrouter/mistral-small-2603` | Not measured | The benchmark has no run of it |

## 8. Limits

- Each model has 1 eval run. Run a model 2 times or more before a final choice.
- All 20 cases are synthetic. The 95 % confidence interval of 18 of 20 is about 0.70 to 0.97.
- The eval allows 60 s per call. This value only measures a model. The product allows 10 s for the model step.
- The prompt `extract@v1` was tuned on the default model.
- Case 13 fails for almost every model. Review its label.
