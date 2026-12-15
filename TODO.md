---
description: "Open items of the project as a whole: the release, the review, the gates and the root configuration."
tags: [todo, root]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: root

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Secure the API before a deployment or real data | `src/api` has basic authentication and an optional TLS pair (ADR 0015), but no sign-on, no access control and no rate limit per caller. [src/api/TODO.md](src/api/TODO.md) lists 17 open security items | owner |
