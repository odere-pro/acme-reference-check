---
description: "Guide to the secure feature: the checks of the local route, the host allowlist and the body limits."
tags: [agents, src]
timestamp: 2026-12-14T10:42:00Z
---

# secure

**Bottom line:** `secure` gives 4 checks that return `True` or `False`: `has_local_route`, `allowed_host`, `media_type_ok` and `size_ok`. It also gives `BasicAuth`, a pure Asynchronous Server Gateway Interface (ASGI) middleware and `TlsConfig`. The caller raises its own error, so the module knows no code of this app.

## Why

The local API sends referral text only to a model on this computer (architecture decision record (ADR) [0004](../../docs/adr/0004-local-http-api.md)). The gateway calls only a host of the allowlist. The API reads one JSON body of at most 1 MiB. This feature serves R-M10.

`secure` is a module of the operations layer of ADR [0013](../../docs/adr/0013-operations-layer.md). It imports only the standard library, and no package of this app. Thus a different project can copy this folder and give it a mapping.

## How

| File | What it holds |
|---|---|
| `checks.py` | `has_local_route(kind, host, policy)`, `allowed_host(host, allowed)`, `media_type_ok(content_type, policy)` and `size_ok(size, policy)` |
| `auth.py` | `BasicAuth(user, password)` with `check(header)`, and `BasicAuthMiddleware`: a pure ASGI middleware with no web framework import |
| `config.py` | `BodyPolicy`, `LocalRoutePolicy` and `TlsConfig`: frozen dataclasses with `from_mapping(mapping)` and their checks |
| `codes.py` | The code strings of `secure` |
| `errors.py` | The plain error classes. Each class has its code string in `code` |
| `__init__.py` | The public names. Import from `secure` |
| `src/secure/tests/` | The tests of the checks and of the configuration |

- **Local route:** `has_local_route` is true only for the kind `ollama` on `localhost`, `127.0.0.1` or `::1`. A `LocalRoutePolicy` changes the kind and the hosts.
- **Allowlist:** `allowed_host` is true only for a host in the given set. The gateway gives the set from `ModelsConfig.allowed_hosts`.
- **Body:** `media_type_ok` reads the media type before the first `;` and ignores the case. `size_ok` is true for a size up to `BodyPolicy.max_bytes`.
- **Basic authentication:** `check` compares the user and the password with `hmac.compare_digest`. An empty user or password raises `BadSecureConfig`. `repr` shows no credential.
- **Middleware:** each path except `/health` needs the credential. A refusal gives 401 with `{"error_code":"unauthorized"}` and calls `on_refuse(reason)` with `no_credential` or `bad_credential`. The caller writes the log event.
- **TLS:** `TlsConfig(cert, key)` takes 2 file paths or none. One path alone raises `BadTlsConfig` with the code `bad_tls_config`. `enabled` is true when both paths are set. `secure` does not open the files.
- **Case:** a policy changes its names to lower case in `__post_init__`, so a direct build and `from_mapping` give the same policy.
- **Configuration:** a bad value in a policy raises `BadSecureConfig` with the code `bad_config`. `secure` reads no environment variable and no file.
- **Glue:** `api.guard` raises `RemoteRouteRefused`, and `TlsConfigRefused` for `bad_tls_config`. `api.intake` raises `Refused` with `unsupported_media_type` or `body_too_large`. `gateway` raises `GatewayRefused` with `host_refused`.
- **Personal data:** the gateway calls `privacy.find_pii` itself, because `secure` cannot import `privacy`.
- **Imports:** the import-linter contracts of ADR 0013 in `make lint-layers` stop a change that imports a package of this app.
- **Codes:** `src/pipeline/tests/test_operations.py` proves that each code in `codes.py` is a member of `kernel.Code`.
- **Run:** `uv run pytest src/secure -q`.
