---
description: "The local HTTP API with Swagger: one check per request, codes-only errors and one audit line per request."
tags: [agents, api]
timestamp: 2026-12-09T22:43:07Z
---

# api

**Bottom line:** `api` serves the check over HTTP on 127.0.0.1, for tests on this computer. `POST /v1/check` takes one Fast Healthcare Interoperability Resources (FHIR) R4 Bundle. It returns the same JSON as `refgap check`.

## Why

The CLI will not be deployed. An electronic health record (EHR) system calls a service. The owner tests the service from Swagger, sends many requests and sends corrupted bundles. It serves R-M1, R-M8 and R-M10, and the architecture decision record (ADR) [ADR 0004](../../docs/adr/0004-local-http-api.md).

## How

| File | What it holds |
|---|---|
| `app.py` | `create_app`, the routes and the code-only error handlers. Each request goes through `pipeline.service.run`, and `app.py` changes the `Outcome` into a response |
| `intake.py` | The media type, the size limit `MAX_BODY_BYTES` and the closed `reason` of a bad bundle. `secure.media_type_ok` and `secure.size_ok` do the checks |
| `feedback.py` | `POST /v1/feedback`: the closed schema `FeedbackIn`, the `FeedbackLine` of tokens only, `FileFeedbackSink` and `record_feedback` |
| `ports.py` | The `FeedbackSink` port: one method, `write(line)` |
| `fakes.py` | `MemoryFeedbackSink`, the fake for tests. With `broken=True` it raises `FeedbackWriteFailed` |
| `status.py` | `HTTP_STATUS`: the one table from each `Code` to its HTTP status. `START_EXIT`: the exit code of each start fault |
| `guard.py` | `refuse_remote`: the extract model must be on a local `ollama` route, or on the AI Gateway route with a passing eval record ([ADR 0019](../../docs/adr/0019-production-route-in-the-api.md)). `secure.has_local_route` and `secure.has_gateway_route` do the checks. `require_access`: the sign-on settings and the key file must be good, or with `REFGAP_AUTH_MODE=basic` the API user and password must be set, else `api_auth_missing`. `require_tls`: the TLS certificate and key are both set or both empty, else `bad_tls_config` |
| `care.py` | `CareTable` and `load_care`: the care relationship of each clinician ID to the patient IDs. `NoCareRelationship` gives `no_care_relationship` |
| `care.yaml` | The synthetic care table: the claim name of the clinician ID and the patient IDs of each clinician |
| `server.py` | `ServerPolicy` and `load_server`: the uvicorn limits, the rate limit and the warm-up retry time. A bad `server.yaml` gives `bad_config` |
| `server.yaml` | `timeout_keep_alive_s`, `limit_concurrency`, `backlog`, `rate_per_minute`, `burst` and `ready_retry_s` |
| `contract.py` | The answers of each route for the OpenAPI schema: each status, its codes and its body. `HTTP_STATUS` gives the status of each code. `FhirResponse` is the response of a result, with the media type `application/fhir+json` |
| `docs.py` | `docs_on`, `openapi_url` and `mount_docs`: Swagger at `/docs` and the schema at `/openapi.json`, only with `REFGAP_API_DOCS=on` |
| `swagger/` | The vendored files of `swagger-ui-dist` 5.36.0 (Apache-2.0, with `LICENSE.txt` and `NOTICE.txt`), the page `docs.html` and the start script `init.js` |
| `examples.py` | The Swagger examples: synthetic bundles and corrupted copies. `x-refused` marks a media type that the API refuses |
| `main.py` | `refgap-api`: uvicorn on 127.0.0.1:8000 with the limits of `server.yaml`, and with TLS when both TLS paths are set. A start fault prints one line `<code>: <message>` and no traceback |
| `__main__.py` | `python -m api` runs `main.main` |

- **Start:** the server does not start without `AUDIT_HMAC_KEY` or `AUDIT_HMAC_KEY_ID` (exit 3). It does not start with a remote model route other than the AI Gateway route (exit 2, `remote_route_refused`).
- **Credential:** the server does not start without `REFGAP_OIDC_ISSUER`, `REFGAP_OIDC_AUDIENCE` or a readable key file at `REFGAP_OIDC_JWKS` (exit 2, `api_auth_missing`). With `REFGAP_AUTH_MODE=basic`, it needs `REFGAP_API_USER` and `REFGAP_API_PASSWORD` in place of them.
- **TLS:** `REFGAP_TLS_CERT` and `REFGAP_TLS_KEY` are optional as a pair. Both paths go to uvicorn as `ssl_certfile` and `ssl_keyfile`. One path alone, or a path to a file that the server cannot read, stops the start (exit 2, `bad_tls_config`). The message holds no path, and the server uses plain HTTP with no paths. The start checks the TLS pair before it builds the app, so one TLS path alone gives exit 2 also without `AUDIT_HMAC_KEY`. The server binds only 127.0.0.1 ([ADR 0015](../../docs/adr/0015-api-access.md)).
- **Access:** `secure.BearerMiddleware` checks the access token of each request except `/health` and `/ready` ([ADR 0024](../../docs/adr/0024-oidc-access-tokens.md)). With `REFGAP_AUTH_MODE=basic`, `secure.BasicAuthMiddleware` checks it ([ADR 0015](../../docs/adr/0015-api-access.md)). A refusal gives 401 `unauthorized`, one log event with a reason code and one counter. No check runs and no audit line is written.
- **Audit user:** with an access token, the audit line and the feedback line hold the token `sub`. With basic authentication, they hold `api-user`.
- **Care relationship:** with an access token, the check reads the clinician ID from the claim of `care.yaml`. The patient of the bundle must be in the list of that clinician (PDL 4 kap 1 §). Else the API gives 403 `no_care_relationship` before a model call, and writes one audit line with `result=no_care_relationship`. A bad `care.yaml` stops the start (exit 2, `bad_config`). Basic authentication has no clinician ID, so it skips the check, for local runs only.
- **Rate limit:** `secure.RateLimitMiddleware` gives each caller `burst` requests, then `rate_per_minute` requests each minute (`server.yaml`). The key is the token `sub`, else the client address. Too many requests give 429 `rate_limited` with `Retry-After`, one log event and one counter, and no audit line. `/health` and `/ready` have no limit. A request with a bad token gets 401 before the rate limit, so it takes no token of the bucket.
- **Server limits:** uvicorn gets `timeout_keep_alive`, `limit_concurrency` and `backlog` from `server.yaml`. Over `limit_concurrency`, uvicorn gives 503.
- **Status codes:** a result gives 200, also with `degraded: true`. A refusal gives 401 `unauthorized`, 403 `no_care_relationship` or 429 `rate_limited`. A bad body gives 413 `body_too_large`, 415 `unsupported_media_type` or 422 `bad_bundle` with a `reason`. An error gives 500 `error`, and `/ready` gives 503 `model_not_ready`.
- **Readiness:** at start, `create_app` sends one synthetic text to the model through `pipeline.warm_up` and writes no audit line. `/ready` gives 200 when the warm-up passed and the breaker of the model is closed. After a failed warm-up, `/ready` tries the warm-up again, at most one time in each `ready_retry_s` seconds. `/health` stays static. Both need no credential, because a probe cannot send one and the answer holds a code only.
- **Feedback:** `POST /v1/feedback` takes `request_id` (a token), `element` (a name of the checklist) and `action` (`dismiss`, `send_anyway` or `accept`). It writes one line of tokens only to `out/feedback.jsonl`, and no audit line. Another field, a value that is not a token, an unknown element or an unknown action gives 422 `bad_request`. A failed write gives 503 `feedback_write_failed`. It needs the credential.
- **Reasons:** `not_json`, `not_fhir_bundle`, `not_one_service_request`, `not_one_patient`, `no_authored_on`.
- **Rules:** an error response holds codes only, never request text. A 200 response holds the masked quotes in `evidence`, as the CLI output does. Do not use the FastAPI default 422 handler, because it echoes the input.
- **Rules:** the handler catches each error and returns `error`, so no traceback reaches the uvicorn log. Each request writes one audit line, in a `finally` block.
- **Rules:** the catch-all handler of the app logs `check_error` with the error class name, never the message, and writes one `error` audit line through `pipeline.service.failed`.
- **Rules:** `create_app` copies `models.yaml` to a private file at start and checks that copy. An edit of `models.yaml` while the server runs has no effect. Restart the server to use it.
- **Rules:** the handler reads the body in parts and stops at `MAX_BODY_BYTES`, also when the request has no `Content-Length`.
- **Rules:** do not import `httpx` and do not write a URL in this folder. The one-door test scans for both.
- **Swagger:** `/docs` and `/openapi.json` give 404 unless `REFGAP_API_DOCS=on`. `make api` sets it, and the page loads its script, style and icon from `/docs/static/`, not from a content delivery network (CDN). `test_docs.py` pins the SHA-256 of each vendored file. To update Swagger, replace the files and the hashes in one change. `devkit.toml` lets the personal data scan skip only `swagger-ui-bundle.js`, because its code holds a digit table and a placeholder e-mail address. A browser cannot send an access token, so use Swagger with `REFGAP_AUTH_MODE=basic`.
- **Headers:** `secure.SecurityHeadersMiddleware` is the outermost middleware, so each response, also a 401 or a 429, has the security headers. The content security policy (CSP) of `/docs` allows only scripts from the server. The API adds no cross-origin resource sharing (CORS) middleware.
- **Schema:** a new code of a route goes in `contract.py`. `test_contract.py` sends real requests and compares each answer with the schema. It also compares the schema with the status table of `docs/usage.md`.
- **Run:** `make api`, then open Swagger at `127.0.0.1:8000/docs`.
- **Tests:** `src/api/tests/test_api.py` uses a fake model and `fastapi.testclient`. `make test` removes the 2 TLS variables of the shell, in `SAFE_ENV`.
- **Docs:** [docs/usage.md](../../docs/usage.md), [TODO.md](TODO.md) for the open security items.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `app.py` | module | The local API runs one check per request and writes one audit line. An error holds no request text. |
| `care.py` | module | A clinician reads only the patients of the care table. |
| `app.py` | `internal` | An error outside the check logs its class name and writes one audit line. The response holds the code only. |
| `app.py` | `__call__` | The response goes out only after its audit line is written. A failed audit write gives 503. |
| `feedback.py` | module | A feedback line holds tokens only: no free text of the GP and no referral text. The action is one of a closed list. |
| `examples.py` | module | Swagger shows synthetic bundles only. |
| `guard.py` | module | The local API sends referral text only to a model on this computer. |
| `guard.py` | `refuse_remote` | The selected model must be local, or on an allowed AI Gateway host with a passing eval. Each other cloud model stops the API. |
| `intake.py` | module | The API reads only one FHIR R4 Bundle in JSON. Other formats, such as HL7 v2, are refused. |
