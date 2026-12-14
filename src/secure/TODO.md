---
description: "Open items of secure."
tags: [todo, src, secure]
timestamp: 2026-12-14T10:42:00Z
---

# TODO: secure

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Stop one bad client from locking out the others | `Throttle` in `src/secure/auth.py` counts wrong passwords per client address. After 3 wrong tries, it refuses each request from that address, also a correct one, for 1 s, then 2 s, up to 60 s. Behind a proxy all callers share 1 address, so 1 bad client blocks all | owner |
