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
| `ports.py` | The port `ModelClient` and the type `ClientFactory` |
| `fakes.py` | `FakeModel` and `FakeFactory`: the fake client of the contract test |
| `door.py` | `Gateway`, `Reply`, the error classes and the time limit `TIME_LIMIT_S` of 10 seconds |
| `clients.py` | `AgentClient` and `real_factory`: the only file that imports the provider library `pydantic_ai`. `model_digest` and `real_digests`: the digest of the build that a route serves |
| `__init__.py` | The public names. Import from `gateway`, not from `gateway.door` |
| `tests/test_gateway.py` | Tests with a fake client |
| `tests/test_client_contract.py` | The contract test: `AgentClient` with a fake HTTP transport and `FakeModel` give the same host, answer and fault code |
| `tests/test_clients.py` | Tests of `AgentClient` with a fake HTTP transport: the OpenRouter settings in the request body |
| `tests/test_client_tls.py` | Tests of the client pair of mutual TLS, with a synthetic pair that the test makes with `openssl` |
| `tests/test_digest.py` | Tests of `model_digest` for each route kind |
| `tests/test_time_budget.py` | Tests of the time that the gateway gives to each model call |
| `tests/test_tokens.py` | Tests of the token counts in the model call event |

- **Refusals:** `Gateway.call` raises `PiiRefusedError` when `find_pii` finds personal data in the text. It raises `GatewayRefused("host_refused")` when the host of a client differs from the host of its route. It also raises it when `secure.allowed_host` does not find the host in `allowed_hosts`.
- **Allowed hosts:** `ModelsConfig.allowed_hosts` in `src/config/schema.py` builds the set from the route hosts in `models.yaml`. A new route adds its host. The key `allowed_hosts` in `devkit.toml` is a separate list for the regulation check.
- **One call, one model:** `Gateway.call` gets the name of one model and calls that model only. The feature `pipeline` decides the fallback to the local model ([architecture decision record (ADR) 0007](../../docs/adr/0007-model-choice-and-local-fallback.md)).
- **Time limit:** `TIME_LIMIT_S` is the hard limit of 10 s. A caller can lower the limit, never raise it. The value `REMOTE_SHARE` (0.6) in `config` gives an OpenRouter model 6 s of the 10 s ([ADR 0002](../../docs/adr/0002-model-time-limit-10s.md)). The function `resilience.call_with_limit` runs the call in a thread. A late call raises `GatewayTimeout`.
- **Faults:** a model error raises `GatewayFailed` (`model_error`). A missing key at call time gives `key_missing`, a refused key (`ModelAuthenticationError`) gives `model_auth_error` and an unknown model (`ModelNotFoundError`) gives `model_not_found`. A late call raises `GatewayTimeout` (`time_out`). Each call gets the rest of the limit as `timeout_s`, and the HTTP request to the model stops at that time. A refusal raises `GatewayRefused` (`pii_refused`, `host_refused`). The caller then gives the rules-only result.
- **Logs and traces:** `observe.model_step` wraps each call, from the PII check to the answer. Thus a refusal and a client that cannot start also write their event. Each call writes one `model_call` log event and one `model_step` span with the model, the route, the time and the outcome code. The event also holds `in_tokens` and `out_tokens`: the counts that `AgentClient` reads from the property `usage` of the run result. A client that returns a plain `str` gives 0. No prompt and no answer go to a log or a span.
- **OpenRouter settings:** an OpenRouter route uses `OpenRouterModel`, so the `openrouter_reasoning` setting of a model goes in the `reasoning` field of the request body. `AgentClient` sends the `provider` settings of the route and of the model in the `provider` field (R-S2). The route settings win, so a model cannot loosen `data_collection` or `zdr`. A route of another kind with `provider` settings raises `bad_config`, because that client cannot send them.
- **Model digest:** `model_digest` asks the route for the build of a model ([ADR 0018](../../docs/adr/0018-eval-bound-to-model-build.md)). An `ollama` route gives the `digest` of `/api/tags`. An `openrouter` route gives the `canonical_slug` of `/models`. An `openai_compatible` route gives no digest and makes no call. An error or an unknown model gives no digest. The value is a token: no log line holds it.
- **Mutual TLS:** a route can have `client_cert` and `client_key` ([ADR 0019](../../docs/adr/0019-production-route-in-the-api.md)). `client_tls` loads the pair into an `ssl.SSLContext` one time for each pair. A renewed pair at the same path loads only after a restart. `tls_client` makes a new `httpx2` client with that context for each `AgentClient`. It keeps no connection, because each call has its own thread and event loop. The server certificate is still checked against the system trust store.
- **Pair faults:** a file that is gone or a bad pair at call time gives `bad_config`, so the gateway gives `model_error`. A route with a pair refuses a given `http_client` with `bad_config`. Only tests give a client.
- **Real host:** `AgentClient.host` is the host of the endpoint that the provider calls, not the host of the configuration. `allowed_host` checks that host.
- **Model settings:** `AgentClient` sets temperature 0, no tools and traces without content. A change needs a new eval run ([spec/04-models.md](../../spec/04-models.md)).
- **Run:** `uv run pytest src/gateway -q`: runs the gateway tests.
- **Docs:** [spec/04-models.md](../../spec/04-models.md) lists the models and the data rules.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `clients.py` | module | Real model clients. This is the only file that imports a model provider library. |
| `clients.py` | `_routing` | The route settings win over the model settings. A route that cannot send them is refused. |
| `door.py` | module | The one model door. It refuses unmasked text and hosts off the allowlist and stops slow calls. |
| `clients.py` | `model_digest` | The digest is the build that the route serves now, or none. None never passes the eval gate. |
| `clients.py` | `complete` | A refused key and an unknown model keep their closed code. Each other model error is `model_error`. |
| `door.py` | `_run` | A client fault with a closed code keeps that code through the time limit. |
| `door.py` | `call` | One call to the selected model. A caller can lower the 10 s limit, never raise it. |
| `tests/test_one_door.py` | `bypasses` | A model library or a model host outside the gateway is a second door to a model. |
