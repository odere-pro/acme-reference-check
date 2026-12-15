---
description: "Open items of secure."
tags: [todo, src, secure]
timestamp: 2026-12-14T10:42:00Z
---

# TODO: secure

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Give `_refuse` of `auth.py` a realm parameter | `token.py` has its own `_refuse`, a copy with the realm `Bearer`. A change of `auth.py` changes the eval code hash of `gateway`, so the copy waits for the next eval run | owner |
