---
description: "The decision to let the API use the production route when its host is on the allowlist and its model passed the eval."
tags: [adr, docs, api]
timestamp: 2026-12-14T19:28:03Z
---

# ADR 0019: the production route in the API

**Bottom line:** the API accepts an `openai_compatible` route when its host is on the allowlist and its model has a passing eval record. The API still refuses each other route that is not local. The connection to the AI Gateway uses mutual TLS when the route names a client pair. The owner chose this option.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14 |
| Requirement | R-M4 |
| Source | `src/api/guard.py`, `src/gateway/clients.py`, `src/config/loader.py`, `src/secure/checks.py`, `src/secure/config.py`, `models.production.yaml`, `devkit.toml`, [ADR 0004](0004-local-http-api.md), [ADR 0015](0015-api-access.md), [ADR 0018](0018-eval-bound-to-model-build.md) |

## Context

- The target product is a service that the EHR calls (`docs/architecture.md`). The API is the only service entry point.
- `refuse_remote` in `src/api/guard.py` refuses each route that `has_local_route` does not accept. `has_local_route` in `src/secure/checks.py` accepts the `ollama` kind on a local host only.
- The production route in `models.production.yaml` is `openai_compatible`, with the host `ai-gateway.acme.example`. Thus the API refuses the production route with `remote_route_refused`.
- `allowed_hosts` in `devkit.toml` lists `ai-gateway.acme.example`. The gateway checks each host against this list.
- On 2026-12-14 the connection to the AI Gateway had no mutual TLS. The update of 2026-12-15 adds the client pair.

## Options

1. **Keep the refusal.** The API stays a local test tool. The production route runs from the CLI only.
2. **A new entry point for production.** A second service uses the production route. The API stays local. This doubles the entry code.
3. **Accept the production route in the API with 2 conditions.** The host of the route is on the allowlist, and the model has a passing eval record. Each other route that is not local stays refused.

## Decision

Option 3. The owner chose it. The code will obey these rules:

- `secure` gets a pure policy beside `has_local_route`, such as `GatewayRoutePolicy`. It accepts the kind `openai_compatible` with a host on the allowlist.
- `refuse_remote` accepts a route when `has_local_route` accepts it, or when the new policy accepts it and the model has a passing eval record ([ADR 0018](0018-eval-bound-to-model-build.md)).
- Each other route, such as `openrouter`, still gives `remote_route_refused`.
- A host off the allowlist still gives `remote_route_refused`.
- The API still binds to 127.0.0.1 ([ADR 0004](0004-local-http-api.md)) and still needs basic authentication ([ADR 0015](0015-api-access.md)).
- A route can name a client pair for mutual TLS: `client_cert` and `client_key`, the paths of 2 Privacy-Enhanced Mail (PEM) files. The gateway client sends the certificate on each call to that route.

## Consequences

- The API can run the production route with synthetic data.
- The masked text goes to the AI Gateway. The mask and the host check of the gateway stay before each call (R-M4).
- The production route needs an eval record before the start. `models.production.yaml` has none yet.
- A deployment with real data still needs the client pair in `models.production.yaml`, a sign-on and the other items of `src/api/TODO.md`.
- The owner and the AI Gateway team give the client pair. The files never go in this repo.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The production route starts with an eval record | `src/api/tests/test_production_route.py` in `make test` | The start stops with `remote_route_refused` |
| A host off the allowlist stays refused | `src/api/tests/test_production_route.py` in `make test` | An `openai_compatible` route with a host off the allowlist starts |
| A route with a client pair sends its certificate | `src/gateway/tests/test_client_tls.py` in `make test` | The HTTP client of the route has no context with the pair |
| A missing file of the pair stops the start | `src/config/tests/test_client_pair.py` in `make test` | `load_models` accepts a path to a file that does not exist |
| The `openrouter` route stays refused | `src/api/tests` in `make test` | The API starts with an `openrouter` route |

The change of plan card C7 builds this record:

- `GatewayRoutePolicy` in `src/secure/config.py` and `has_gateway_route` in `src/secure/checks.py`. The default host is `ai-gateway.acme.example`.
- `refuse_remote` in `src/api/guard.py` accepts the gateway route when its eval record has `result: pass`. `preflight` then checks the prompt, the model id and the digest ([ADR 0018](0018-eval-bound-to-model-build.md)).
- The tests `src/api/tests/test_production_route.py` and `src/secure/tests/test_checks.py`.

## Update 2026-12-15: mutual TLS

- `Route` in `src/config/schema.py` has the optional fields `client_cert` and `client_key`. A route needs both or neither.
- `load_models` in `src/config/loader.py` stops the start with `bad_config` when a file of the pair does not exist. The error holds the field place, not the path.
- `client_tls` in `src/gateway/clients.py` loads the pair into an `ssl.SSLContext` one time for each pair. A renewed pair needs a restart.
- `tls_client` gives each `AgentClient` a new `httpx2` client with that context. A route with a pair refuses a given `http_client` with `bad_config`.
- `models.production.yaml` has no pair yet. The owner sets the 2 paths before a test with real data.
