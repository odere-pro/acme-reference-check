---
description: "Guide to the secure feature: the checks of the local route, the host allowlist and the body limits."
tags: [agents, src, secure]
timestamp: 2026-12-14T10:42:00Z
---

# secure

**Bottom line:** `secure` gives 5 checks that return `True` or `False`: `has_local_route`, `has_gateway_route`, `allowed_host`, `media_type_ok` and `size_ok`. It also gives `BasicAuth`, `BearerAuth`, 2 pure Asynchronous Server Gateway Interface (ASGI) middlewares and `TlsConfig`. The caller raises its own error, so the module knows no code of this app.

## Why

The local API sends referral text only to a model on this computer (architecture decision record (ADR) [0004](../../docs/adr/0004-local-http-api.md)). The gateway calls only a host of the allowlist. The API reads one JSON body of at most 1 MiB. This feature serves R-M10.

`secure` is a module of the operations layer of ADR [0013](../../docs/adr/0013-operations-layer.md). It imports the standard library and PyJWT, and no package of this app. Thus a different project can copy this folder and give it a mapping.

## How

| File | What it holds |
|---|---|
| `checks.py` | `has_local_route(kind, host, policy)`, `has_gateway_route(kind, host, policy)`, `allowed_host(host, allowed)`, `media_type_ok(content_type, policy)` and `size_ok(size, policy)` |
| `auth.py` | `BasicAuth(user, password)` with `check(header)`, `Throttle`, and `BasicAuthMiddleware`: a pure ASGI middleware with no web framework import |
| `token.py` | `BearerAuth(issuer, audience, jwks, now)` with `verify(header)`, which gives a `Verdict`, and `BearerMiddleware` |
| `headers.py` | `SecurityHeadersMiddleware(app, docs_prefixes)` and `policy(path, docs_prefixes)` |
| `bucket.py` | `TokenBucket(rate_per_s, burst, monotonic)` with `take(caller)`, `caller(scope)` and `RateLimitMiddleware` |
| `config.py` | `BodyPolicy`, `LocalRoutePolicy`, `GatewayRoutePolicy` and `TlsConfig`: frozen dataclasses with `from_mapping(mapping)` and their checks |
| `codes.py` | The code strings of `secure` |
| `errors.py` | The plain error classes. Each class has its code string in `code` |
| `__init__.py` | The public names. Import from `secure`. Import `token` and the modules that came after it from their own module, so the eval code hash of `gateway` does not change |
| `tests/` | The tests of the checks, the configuration, the TLS pair, the middleware, the throttle (`test_auth.py`), the access token (`test_token.py`, with synthetic keys made at test time), the rate limit (`test_bucket.py`) and the security headers (`test_headers.py`) |

- **Local route:** `has_local_route` is true only for the kind `ollama` on `localhost`, `127.0.0.1` or `::1`. A `LocalRoutePolicy` changes the kind and the hosts.
- **Gateway route:** `has_gateway_route` is true only for the kind `openai_compatible` on an allowed AI Gateway host. The default host is `ai-gateway.acme.example`. A `GatewayRoutePolicy` changes the kind and the hosts ([ADR 0019](../../docs/adr/0019-production-route-in-the-api.md)).
- **Allowlist:** `allowed_host` is true only for a host in the given set. The gateway gives the set from `ModelsConfig.allowed_hosts`.
- **Body:** `media_type_ok` reads the media type before the first `;` and ignores the case. `size_ok` is true for a size up to `BodyPolicy.max_bytes`.
- **Basic authentication:** `check` compares the user and the password with `hmac.compare_digest`. An empty user or a password with fewer than `MIN_PASSWORD_CHARS` (16) characters raises `BadSecureConfig`. `repr` shows no credential.
- **Middleware:** each path except an open path needs the credential. The default open path is `/health` only. `api.create_app` opens `/health` and `/ready` (`OPEN_PATHS` in `src/api/app.py`). A refusal gives 401 with `{"error_code":"unauthorized"}` and calls `on_refuse(reason)` with `no_credential` or `bad_credential`. The caller writes the log event.
- **Access token:** `BearerAuth.verify` accepts only an RS256 JSON Web Token (JWT) with a key of the JSON Web Key Set (JWKS) mapping. The token must have the given issuer and audience, a `sub` that matches `SUBJECT_RE`, and an `exp` that is not past by the clock `now`. `SUBJECT_RE` has no `@`, so an e-mail address cannot be a `sub` and cannot reach the audit line. A refusal gives a `Verdict` with one reason code. A token that lives longer than `MAX_LIFETIME_S` (1 h) gets `long_lifetime`. `BearerMiddleware` puts the claims in `scope["state"]["claims"]` ([ADR 0024](../../docs/adr/0024-oidc-access-tokens.md)).
- **Rate limit:** `TokenBucket` gives each caller `burst` tokens and adds `rate_per_s` tokens each second. A request takes one token. The key of a caller is the token `sub`, else the client address. The bucket keeps at most `MAX_CALLERS` (1024) callers and drops the oldest. `RateLimitMiddleware` gives 429 with `{"error_code":"rate_limited"}` and a `Retry-After` header, and calls `on_refuse("rate_limited")`. The clock is the function `monotonic`, so a test uses a fake time.
- **Security headers:** `SecurityHeadersMiddleware` sets `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store` and `Content-Security-Policy` on each HTTP response. It replaces a header of the same name. A path that starts with a docs prefix gets `DOCS_POLICY`, which allows scripts and styles from the server only. Each other path gets `API_POLICY`, which allows nothing.
- **Test keys:** the tests make their signing keys at test time with no seed. `cryptography` takes no seed, and a committed private key fails the secret scan. The results do not depend on the key.
- **Slow-down:** `Throttle` counts the wrong credentials of each client host. After 3 wrong tries, each new wrong try blocks the host for 1 s, then 2 s, 4 s and up to 60 s. The middleware checks the credential first, so a correct credential always passes and clears the count ([ADR 0022](../../docs/adr/0022-throttle-after-the-credential-check.md)). A wrong credential from a blocked host gets 401 and `on_refuse("too_many_tries")`. A request with no credential does not count.
- **Slow-down clock:** `Throttle` takes the clock function `monotonic`, so a test uses a fake time and no `sleep`. The refusal event has no source, because an address is personal data.
- **TLS:** `TlsConfig(cert, key)` takes 2 file paths or none. One path alone raises `BadTlsConfig` with the code `bad_tls_config`. `enabled` is true when both paths are set. `secure` does not open the files.
- **Case:** a policy changes its names to lower case in `__post_init__`, so a direct build and `from_mapping` give the same policy.
- **Configuration:** a bad value in a policy raises `BadSecureConfig` with the code `bad_config`. `secure` reads no environment variable and no file.
- **Glue:** `api.guard` raises `RemoteRouteRefused`, and `TlsConfigRefused` for `bad_tls_config`. `api.intake` raises `Refused` with `unsupported_media_type` or `body_too_large`. `gateway` raises `GatewayRefused` with `host_refused`.
- **Personal data:** the gateway calls `privacy.find_pii` itself, because `secure` cannot import `privacy`.
- **Imports:** the import-linter contracts of ADR 0013 in `make lint-layers` stop a change that imports a package of this app.
- **Codes:** `src/pipeline/tests/test_operations.py` proves that each code in `codes.py` is a member of `kernel.Code`.
- **Run:** `uv run pytest src/secure -q`.

- **Patterns:** [docs/patterns.md](../../docs/patterns.md) gives the patterns of this module, their gates and the steps to extend them.

### Reuse in another project

Copy the folder `src/secure/` to the source root of the other project. Card D1 proved that the copy imports and passes its tests with no other package of this app on the path.

1. Copy the 9 `.py` files and the folder `tests/`. Leave out `AGENTS.md` and `TODO.md`, or write new ones.
2. Add `pyjwt[crypto]`. The other files use only the standard library. The tests use `pytest`.
3. Register the test mark `req` in the `pytest` configuration, or remove the marks.
4. Build the policies from a mapping: `BodyPolicy.from_mapping({"max_bytes": 1048576, "media_types": [...]})`, `LocalRoutePolicy.from_mapping({"kind": "ollama", "hosts": [...]})` and `TlsConfig.from_mapping({"cert": ..., "key": ...})`.
5. Read the user and the password from the secret store of the host app. Give them to `BasicAuth(user, password)`. Do not give a default value.
6. For an access token, read the JWKS file in the host app and give its mapping to `BearerAuth(issuer, audience, jwks, now)`. Wrap the web app with `BearerMiddleware(app, auth, on_refuse, open_paths)`.
7. For a rate limit, give `TokenBucket(rate_per_s, burst)` to `RateLimitMiddleware(app, bucket, on_refuse, open_paths)`. Add it inside the access middleware, so that the key is the token `sub`.
8. For the security headers, wrap the web app with `SecurityHeadersMiddleware(app, docs_prefixes)` as the outermost middleware.
9. Or wrap the web app: `BasicAuthMiddleware(app, auth, on_refuse, open_paths, throttle)`. `on_refuse(reason)` writes the log event of the host app.
10. Map each code of `codes.py` to a code of the host app: `bad_config`, `unauthorized`, `bad_tls_config` and `rate_limited`.

- **Ports:** `secure` has no port. Each check takes values and returns `True` or `False`.
- **Files:** `secure` does not open the TLS files. The host app gives the 2 paths to its server.
