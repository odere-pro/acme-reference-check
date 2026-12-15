---
description: "The decision on access to the local API: basic authentication is required, TLS is an optional pair of files, and no credential has a default."
tags: [adr, docs, api]
timestamp: 2026-12-14T09:59:05Z
---

# ADR 0015: basic authentication and optional TLS on the local API

**Superseded:** [ADR 0024](0024-oidc-access-tokens.md) replaces basic authentication with an OpenID Connect (OIDC) access token. Basic authentication stays only when `REFGAP_AUTH_MODE=basic`.

**Bottom line:** the local API requires basic authentication on each route except `/health`. The user and the password come from the environment and have no default. TLS is optional, as a pair of a certificate file and a key file. The API still binds only to 127.0.0.1.

| Field | Value |
|---|---|
| Status | Superseded by [ADR 0024](0024-oidc-access-tokens.md) for access. The TLS pair stays |
| Date | 2026-12-14 |
| Requirement | R-M10 |
| Source | `src/api/app.py`, `src/api/main.py`, `src/api/guard.py`, `src/api/TODO.md`, [ADR 0004](0004-local-http-api.md) |

## Context

Architecture decision record (ADR) [0004](0004-local-http-api.md) gave the local API no login. Each process on this computer can send a bundle to the API. `src/api/TODO.md` lists the login as an open security item.

## Options

1. **No login.** The API stays as before. Each local process can call it.
2. **A token or a sign-on service.** This needs decisions from the owner on sign-on and hosting.
3. **Basic authentication with a constant-time compare, and optional TLS.** The standard library is sufficient. A later sign-on can replace the middleware.

## Decision

Option 3. The code obeys these rules:

- `secure.BasicAuth.check(header)` compares the user and the password with `hmac.compare_digest`.
- A pure middleware in `secure` calls `BasicAuth`. It uses the standard Python web interface and imports no web framework.
- `REFGAP_API_USER` and `REFGAP_API_PASSWORD` are required for the start of the API. They have no default and they have `repr=False`.
- A missing value stops the start with the code `api_auth_missing` and exit 2.
- `/health` stays open.
- A refused request gives 401 and the code `unauthorized`. It writes one log event and one counter. No check runs, and no audit line is written.
- `secure.TlsConfig(cert, key)` takes both files or none. `REFGAP_TLS_CERT` and `REFGAP_TLS_KEY` go to `uvicorn`.
- One file without the other stops the start with the code `bad_tls_config` and exit 2.
- The API binds only to 127.0.0.1 ([ADR 0004](0004-local-http-api.md)).

## Consequences

- A local process must know the credential to send a bundle.
- Basic authentication without TLS sends the password as plain text on the loopback interface. TLS closes that gap when the owner gives the 2 files.
- `make api` and the demo steps must set the 2 variables.
- The new codes need a fault group and a row in each table of [ADR 0010](0010-error-codes-and-end-states.md).

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| A request without a credential is refused | An outcome test in `make test` | A request with no header gives a status other than 401, or writes an audit line |
| A wrong password is refused | An outcome test in `make test` | A request with a wrong password gives a status other than 401, or writes an audit line |
| No default credential | An outcome test in `make test` | An empty `REFGAP_API_USER` or `REFGAP_API_PASSWORD` does not stop the start with exit 2 |
| TLS is a pair | An outcome test in `make test` | One TLS file alone does not stop the start with exit 2 |

Card C4 adds basic authentication and the first 3 tests. Card C5 adds TLS and the pair test. Then card C5 sets this ADR to Accepted.

**Reviewer checks:** the reviewer checks that no log entry and no error text holds the credential.
