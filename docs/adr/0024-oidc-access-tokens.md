---
description: "The decision on access to the API: an OpenID Connect (OIDC) access token signed with RS256. Basic authentication stays only for local runs."
tags: [adr, docs, api]
timestamp: 2026-12-15T12:00:00Z
---

# ADR 0024: OIDC access tokens on the API

**Bottom line:** the API accepts only an access token from the OpenID Connect (OIDC) sign-on of the EHR. The token is a JSON Web Token (JWT). It must have an RS256 signature of a key in a local key file. It must have the configured issuer and audience, and it must not be expired. Basic authentication of [ADR 0015](0015-api-access.md) stays only when `REFGAP_AUTH_MODE=basic`, for local runs.

This ADR supersedes ADR 0015 for access. The TLS pair of ADR 0015 does not change.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 |
| Requirement | R-M10 |
| Source | `src/secure/token.py`, `src/api/guard.py`, `src/api/app.py`, `src/api/TODO.md`, [ADR 0015](0015-api-access.md), [ADR 0013](0013-operations-layer.md) |
| Supersedes | [ADR 0015](0015-api-access.md), the access part |

## Context

- ADR 0015 gave the API one shared user and password. The audit line cannot tell who asked, and no code can check the care relationship of the caller.
- `src/api/TODO.md` asked for the sign-on of the EHR (OIDC) or mutual TLS before a deployment. The owner chose OIDC access tokens.
- The vault note `wiki/security/Orchestrated agent security.md` of `sdlc-vault` asks for short-lived tokens in place of shared secrets. A JWT with `exp` is a short-lived token.

## Options

1. **Keep basic authentication.** One shared secret, no user identity.
2. **Mutual TLS.** It names the calling system, not the clinician.
3. **An OIDC access token, checked with a local key file.** The token names the user in `sub`. The check needs no network call.

## Decision

Option 3. The code obeys these rules:

- `secure.BearerAuth` checks the token with PyJWT. It accepts only the algorithm RS256. A token with `none`, HS256 or another algorithm gets `bad_algorithm`.
- The token must have `exp`, `iss`, `aud` and `sub`. The issuer and the audience must be equal to `REFGAP_OIDC_ISSUER` and `REFGAP_OIDC_AUDIENCE`.
- The keys come from a JSON Web Key Set (JWKS) file at `REFGAP_OIDC_JWKS`. The API reads the file one time at the start. The API does not get keys from the network.
- `secure.BearerAuth` checks `exp` and `nbf` with the clock of the app, so a test uses a fixed clock. A token with an `exp` more than 1 h after now gets `long_lifetime`, so each token is short-lived.
- A missing setting or a bad key file stops the start with `api_auth_missing` and exit 2.
- A refused request gives 401 `unauthorized` and `WWW-Authenticate: Bearer`. The log event has the reason code only: `no_credential`, `bad_token`, `bad_algorithm`, `bad_signature`, `bad_issuer`, `bad_audience`, `expired_token`, `long_lifetime` or `unknown_key`. The log never holds the token.
- A good token puts its claims in the request state. No check runs and no audit line is written for a refusal.
- `REFGAP_AUTH_MODE=basic` turns on basic authentication of ADR 0015 with its throttle of [ADR 0022](0022-throttle-after-the-credential-check.md). Each other value gives OIDC.

## Consequences

- The API needs a sign-on provider and its key file before a deployment.
- `secure` now uses a third-party library, PyJWT with `cryptography`. The import contracts of ADR 0013 still hold, because PyJWT is not a package of this app.
- A new signing key of the provider needs a new key file and a restart.
- `make api`, the demo and the bench set `REFGAP_AUTH_MODE=basic`.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| Only RS256 passes | `test_a_bad_token_gives_its_reason_code` in `make test` | A token with `none` or HS256 passes |
| A bad token gives a coded 401 with codes only in the log | `test_outcome_a_bad_token_gives_a_coded_401_and_codes_only_in_the_log` in `make test` | The status is not 401, an audit line is written, or the log holds the token |
| No sign-on setting has a default | `test_a_missing_sign_on_setting_stops_the_start` in `make test` | A missing issuer, audience or key file does not stop the start |

**Reviewer checks:** the reviewer checks that no log entry and no error text holds a token or a claim value.
