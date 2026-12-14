---
description: "Open items of secure."
tags: [todo, src]
timestamp: 2026-12-14T10:42:00Z
---

# TODO: secure

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add basic auth to the API | ADR 0015 adds `BasicAuth.check(header)` and a pure ASGI middleware | card C4 |
| Add TLS to the API | ADR 0015 adds `TlsConfig(cert, key)`: both files or none | card C5 |
