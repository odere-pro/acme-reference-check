---
description: "The one model door: how the gateway refuses unsafe calls, stops slow calls and keeps the provider library in one file."
tags: [agents, gateway]
timestamp: 2026-12-08T19:51:31Z
---

# gateway

**Bottom line:** the gateway is the one door to a model. Each model call goes through `Gateway.call` in `src/gateway/door.py`. No other folder imports a provider library.

## Why

Personal data must never reach a model, and a slow model must never block a referral. The gateway enforces both for every caller. It serves requirement R-M4 and the time limit in [decision record 0002](../../docs/adr/0002-model-time-limit-10s.md).

## How

| File | What it holds |
|---|---|
| `door.py` | `Gateway`, `Reply`, the error classes and the time limit `TIME_LIMIT_S` of 10 seconds |
| `clients.py` | `AgentClient` and `real_factory`: the only file that imports the provider library `pydantic_ai` |
| `__init__.py` | The public names. Import from `gateway`, not from `gateway.door` |
| `src/gateway/tests/test_gateway.py` | Tests with a fake client |

- **Refusals:** `Gateway.call` raises `PiiRefusedError` when `find_pii` finds personal data in the text. It raises `GatewayRefused("host_refused")` when the host of a client is not in `allowed_hosts`.
- **Allowed hosts:** `ModelsConfig.allowed_hosts` in `src/config/loader.py` builds the set from the route hosts in `models.yaml`. A new route adds its host. The key `allowed_hosts` in `devkit.toml` is a separate list for the regulation check.
- **Time limit:** one limit of 10 s covers the whole check, all models of the chain included. A caller can lower the limit, never raise it. A late call raises `GatewayTimeout`.
- **Chain:** without a `chain` argument, `role_models` gives the primary model only. With a chain, each step answers in turn. A step stops at its `switch_after_s` time from `models.yaml`. The last step gets the rest of the 10 s.
- **Fallback:** a step error (`model_error`), a step time-out (`time_out`) or an answer that the `accept` check rejects (`bad_schema`) starts the next step. A refusal (`pii_refused`, `host_refused`) stops the call. When each step fails, the call raises the code of the last fault.
- **Logs and traces:** each step writes one `model_call` log event and one `model_step` span with the model, the route, the time and the outcome code. A switch writes `model_switch`. No prompt and no answer go to a log or a span.
- **Model settings:** `AgentClient` sets temperature 0, no tools and traces without content. A change needs a new eval run ([spec/04-models.md](../../spec/04-models.md)).
- **Run:** `uv run pytest src/gateway -q`: runs the gateway tests.
- **Docs:** [spec/04-models.md](../../spec/04-models.md) lists the models and the data rules.
