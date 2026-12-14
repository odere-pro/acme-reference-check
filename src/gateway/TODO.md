---
description: "Open items of gateway."
tags: [todo, gateway]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: gateway

**Bottom line:** 1 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Move `ModelClient` to `gateway/ports.py`, with a `fakes.py` and a contract test | Architecture decision record (ADR) 0008 puts each port in `ports.py`. `ModelClient` is in `door.py`, and `devkit.toml` names `door.py` as the regcheck anchor `gateway_client`. Move the anchor in the same change | owner |
