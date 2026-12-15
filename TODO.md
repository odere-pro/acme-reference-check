---
description: "Open items of the project as a whole: the release, the review, the gates and the root configuration."
tags: [todo, root]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: root

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Secure the API before a deployment or real data | `src/api` has an OIDC access token (ADR 0024), a care relationship check from a synthetic table, a rate limit per caller, security headers, Swagger off by default and an optional TLS pair (ADR 0015). [src/api/TODO.md](src/api/TODO.md) lists the open security items | owner |
