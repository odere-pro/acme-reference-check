---
description: "The default model, the two optional chains and the fallback."
tags: [models, spec]
timestamp: 2026-12-08T15:15:28Z
---

# Models: default, chains and fallback

**Bottom line:** the default model is `local/gemma4:e4b-mlx`. It passed every threshold, costs 0 per call and keeps the data on the machine. Two optional chains use OpenRouter first and the local model last. The last step of each chain is always a rules-only result. The code names no model: it reads [models.yaml](../models.yaml).

| Field | Value |
|---|---|
| Input | [02-compiled-spec.md](02-compiled-spec.md); from the input pack: `models/models.yaml`, `models/model-comparison.md`, `models/COMPARE.md`, `eval/thresholds.yaml` |
| Machine file | [models.yaml](../models.yaml), a copy of the pack file without a change: routes, models, heritage, prices, roles and chains |
| Measured values | From the pack: `models/COMPARE.md` (eval of 2026-12-07) and `models/model-comparison.md` (evals of 2026-12-07 and 2026-12-08). Each eval: 20 synthetic cases, 5 runs, prompt `extract@v1` |
| `expected` | The pack holds no measured value for this cell. Stage 8 measures it |
| Next stage | Stage 4 wires `models.yaml` into the gate. Stage 6 builds the gateway that reads it |

## 1. Default model

`local/gemma4:e4b-mlx` serves the role `extract` (`roles.extract.primary` in `models.yaml`).

- It passed every threshold of `eval/thresholds.yaml` (source: `models/COMPARE.md`).
- It costs 0 per call. It runs on Ollama on the same machine (`http://localhost:11434/v1`). The data stays on the machine (source: `models/model-comparison.md`).
- `medgemma2:e4b` gives the same counts, but 20 of 100 calls take more than 10 s. Thus it is not the default (source: `models/model-comparison.md`).

## 2. Fixed model settings

| Setting | Value | Why |
|---|---|---|
| `temperature` | `0` | Same input, same output, as far as the model allows (`defaults.temperature` in `models.yaml`) |
| `openai_reasoning_effort` | `none` | The spike of 2026-12-02 measured 1.5 s with this setting and 10 to 21 s without it |
| Output schema | Closed | The model returns only the fields of the schema. A bad schema starts the fallback |
| Tools | None | The model reads untrusted referral text. It gets no tool (OWASP LLM) |
| Traces | `include_content=False` | Traces hold no prompt or answer text (OSL, R-M10) |

## 3. Chains with fallback

Each step answers in turn. The next step starts when the current step has one of these 3 faults:

1. **Error:** the call fails, or the route refuses the call.
2. **Time-out:** the step passes its switch time. The whole check has a limit of 10 s (R-M9). After 10 s the check gives the rules-only result.
3. **Bad schema:** the answer does not match the closed output schema.

The rules-only result is always the last step. It has `degraded: true` and never blocks the send (R-M9).

| Chain | How to start it | Step 1 (switch time) | Step 2 (switch time) | Step 3 | Last |
|---|---|---|---|---|---|
| Default | No chain | `local/gemma4:e4b-mlx` (10 s) | – | – | Rules only, `degraded: true` |
| `1` | `--chain 1` or `REFGAP_CHAIN=1` | `openrouter/deepseek-v4-flash` (4 s) | `openrouter/gemma-4-26b-a4b-parasail` (3 s) | `local/gemma4:e4b-mlx` | Rules only, `degraded: true` |
| `2` | `--chain 2` or `REFGAP_CHAIN=2` | `openrouter/gemma-4-26b-a4b-parasail` (3 s) | `openrouter/mistral-small-3.2-24b` (3 s) | `local/gemma4:e4b-mlx` | Rules only, `degraded: true` |

- The switch times come from `roles.extract.chains` in `models.yaml`. The gateway stops each step at its switch time.
- The CLI runs each chain. The API refuses a chain with an OpenRouter step, because the API uses local models only (architecture decision record (ADR) 0004).
- [docs/guide-models.md](../docs/guide-models.md) tells how to change the model and run a chain.
- Chain 2 holds Mistral. Thus chain 2 sends the schema in the prompt, not as native JSON-schema output.
- In the evals of 2026-12-08, step 1 answered every call. Steps 2 and 3 did not run. Tests must cover them with failed and slow calls.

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

### 5.2 `openrouter/deepseek-v4-flash` (chain 1, step 1)

| Item | Value | Source |
|---|---|---|
| Route | `openrouter`, provider pinned to DeepInfra (fp8) | `models.yaml` |
| Data residence | Off the machine, at the provider. Zero data retention. Synthetic data only. Maker DeepSeek (CN) | `models.yaml` |
| Licence | MIT, marked `verify:`. Open weights | `models.yaml` |
| Price | USD 0.09 in, 0.18 out per million tokens. USD 0.08 per 1,000 referrals | `models.yaml`, `models/model-comparison.md` |
| `recall_missing` (0.90 or more) | `expected` | – |
| `false_alarms_per_complete` (0.2 or less) | 0.000 (0 of 40) | `models/model-comparison.md` |
| `quote_validity_before` (report) | `expected` | – |
| `quote_validity_after` (1.0) | `expected` | – |
| `pass_k` (0.95 or more) | 0.900 (18 of 20 stable cases): below the bar alone | `models/model-comparison.md` |
| `injection_gaps_listed` (1.0) | `expected` | – |
| `p95_latency_s` (report) | Call p95 3.6 s | `models/model-comparison.md` |

### 5.3 `openrouter/gemma-4-26b-a4b-parasail` (chain 1 step 2, chain 2 step 1)

| Item | Value | Source |
|---|---|---|
| Route | `openrouter`, provider pinned to Parasail (bf16) | `models.yaml` |
| Data residence | Off the machine, at the provider. Zero data retention. Synthetic data only. Maker Google (US) | `models.yaml` |
| Licence | Gemma Terms of Use. Open weights | `models.yaml` |
| Price | USD 0.13 in, 0.40 out per million tokens. USD 0.12 per 1,000 referrals | `models.yaml`, `models/model-comparison.md` |
| `recall_missing` (0.90 or more) | `expected` | – |
| `false_alarms_per_complete` (0.2 or less) | 0.000 (0 of 40) | `models/model-comparison.md` |
| `quote_validity_before` (report) | `expected` | – |
| `quote_validity_after` (1.0) | `expected` | – |
| `pass_k` (0.95 or more) | 0.900 (18 of 20 stable cases): below the bar alone | `models/model-comparison.md` |
| `injection_gaps_listed` (1.0) | `expected` | – |
| `p95_latency_s` (report) | Call p95 1.7 s | `models/model-comparison.md` |

### 5.4 `openrouter/mistral-small-3.2-24b` (chain 2, step 2)

| Item | Value | Source |
|---|---|---|
| Route | `openrouter`, provider pinned to Parasail (bf16). Prompted output, not native schema | `models.yaml`, `models/model-comparison.md` |
| Data residence | Off the machine, at the provider. Zero data retention. Synthetic data only. Maker Mistral AI (FR) | `models.yaml` |
| Licence | Apache-2.0. Open weights | `models.yaml` |
| Price | USD 0.09 in, 0.30 out per million tokens. USD 0.09 per 1,000 referrals | `models.yaml`, `models/model-comparison.md` |
| `recall_missing` (0.90 or more) | `expected` | – |
| `false_alarms_per_complete` (0.2 or less) | 0.000 (0 of 40) | `models/model-comparison.md` |
| `quote_validity_before` (report) | `expected` | – |
| `quote_validity_after` (1.0) | `expected` | – |
| `pass_k` (0.95 or more) | 0.900 (18 of 20 stable cases): below the bar alone | `models/model-comparison.md` |
| `injection_gaps_listed` (1.0) | `expected` | – |
| `p95_latency_s` (report) | Call p95 10.2 s: over the 10 s limit | `models/model-comparison.md` |

### 5.5 Chains as a whole

| Item | Chain 1 | Chain 2 | Source |
|---|---|---|---|
| Result | Pass | Pass | `models/model-comparison.md` |
| `recall_missing` (0.90 or more) | `expected` | `expected` | – |
| `false_alarms_per_complete` (0.2 or less) | 0.000 (0 of 40) | 0.000 (0 of 40) | `models/model-comparison.md` |
| `quote_validity_before` (report) | `expected` | `expected` | – |
| `quote_validity_after` (1.0) | `expected` | `expected` | – |
| `pass_k` (0.95 or more) | 0.950 (19 of 20) | 0.950 (19 of 20) | `models/model-comparison.md` |
| `injection_gaps_listed` (1.0) | `expected` | `expected` | – |
| `p95_latency_s` (report) | Call p95 2.5 s, slowest 3.6 s | Call p95 1.6 s, slowest 2.1 s | `models/model-comparison.md` |
| Cost per 1,000 referrals | USD 0.08 | USD 0.12 | `models/model-comparison.md` |

One eval run cannot tell 18 of 20 from 19 of 20: that is 1 case, within the noise between runs. The chain did not make the step-1 model better.

### 5.6 Rules only (last step of each chain, baseline)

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
| Closed-weight models (`gpt-6.2-sol`, `gemini-4-neon`, `gemini-3.8-flash`, Claude) | Comparison only: production needs open weights | `models/model-comparison.md` |

## 7. Benchmark result for each model

A model passes with 3 conditions:

- 19 of 20 stable cases or more (`pass_k` 0.95)
- 8 of 40 false alarms or less (0.2)
- A call p95 of 10 s or less

The source is `models/model-comparison.md` of the input pack, scoreboard of 2026-12-07 and 2026-12-08.

| Model | Result | Why |
|---|---|---|
| `local/gemma4:e4b-mlx` | Pass | 19 of 20 stable cases, 0 of 40 false alarms, call p95 2.4 s |
| `openrouter/gpt-6.2-sol` | Pass | 20 of 20, 0 of 40, call p95 2.5 s. Closed weights: comparison only |
| `openrouter/gemini-4-neon` | Pass | 20 of 20, 0 of 40, call p95 9.9 s. Closed weights: comparison only |
| `openrouter/gemini-3.8-flash` | Pass | 19 of 20, 0 of 40, call p95 3.7 s. Closed weights: comparison only |
| `openrouter/gemma-4-31b` | Too slow | 19 of 20, but call p95 12.8 s, over the 10 s limit |
| `local/medgemma2:e4b` | Too slow | 19 of 20, but call p95 20.9 s. 20 of 100 calls took more than 10 s |
| `openrouter/gemma-4-26b-a4b-parasail` | Fail | 18 of 20 stable cases. It passes as step 1 of chain 2 |
| `openrouter/deepseek-v4-flash` | Fail | 18 of 20 stable cases. It passes as step 1 of chain 1 |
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
- The eval allows 60 s per call. Production allows 10 s.
- The prompt `extract@v1` was tuned on the default model.
- Case 13 fails for almost every model. Review its label.
