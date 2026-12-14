---
description: "The decision to check the credential before the throttle, so that the wrong tries of one caller cannot block a correct credential from the same address."
tags: [adr, docs, api]
timestamp: 2026-12-15T10:00:00Z
---

# ADR 0022: the throttle acts only on wrong credentials

**Bottom line:** the middleware checks the credential first. A correct credential always passes. The throttle refuses only a wrong credential from a blocked address. Thus a bad caller behind a proxy cannot block the other callers. The 16-character password floor is the guard against a guess of the password.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 |
| Requirement | R-M10 |
| Source | `src/secure/auth.py`, `src/secure/tests/test_auth.py`, `src/secure/TODO.md`, [ADR 0015](0015-api-access.md) |

## Context

- `Throttle` counts the wrong credentials of each client address. After 3 wrong tries, it blocks the address for 1 s, then 2 s, up to 60 s.
- Before this decision, the middleware read the block first. A blocked address got 401 for each request, also for a correct credential.
- Behind a proxy, all callers share 1 address. One caller with an old password then blocks all callers.
- The API has 1 user. Thus a key of the address and the user name does not separate a bad caller from a good caller.

## Options

1. **Keep the block of the address.** Simple, but 1 bad caller blocks all callers behind 1 proxy.
2. **Key the throttle on the address and the user name.** This does not help, because all callers use the same user name.
3. **Read the address from a proxy header.** This needs a list of trusted proxies. The owner has not given one.
4. **Check the credential first and throttle only the wrong credentials.** A correct credential is never blocked.

## Decision

Option 4. The code obeys these rules:

- `BasicAuthMiddleware` checks the credential before it reads the throttle.
- A correct credential passes and clears the count of its address.
- A request with no credential gets `no_credential`, and it does not count.
- A wrong credential from a blocked address gets `too_many_tries` and does not count. A wrong credential from an address that is not blocked gets `bad_credential` and counts.
- All refusals give the same 401 response.

## Consequences

- One bad caller cannot block a correct credential from the same address.
- `[Assumption]` The throttle no longer slows a guess of the password, because a correct guess passes during a block. The guard against a guess is the password floor of 16 characters (`MIN_PASSWORD_CHARS`). The throttle still marks a series of wrong tries with the event `too_many_tries`.
- A correct credential clears the count of its address. Thus the bad caller behind the same proxy gets its free tries again. The `too_many_tries` events of that caller then start later.
- Option 3 stays possible when the owner names the trusted proxies.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| A correct credential passes during a block | `test_a_correct_credential_passes_while_the_shared_address_is_blocked` in `make test` | A blocked address refuses a correct credential |
| A wrong credential waits longer each time | `test_repeated_wrong_passwords_wait_longer_each_time` in `make test` | The wait does not grow, or it does not end |
| A request with no credential does not count | `test_a_request_without_a_credential_on_a_blocked_address_is_no_credential` in `make test` | A request with no credential gets `too_many_tries` |
