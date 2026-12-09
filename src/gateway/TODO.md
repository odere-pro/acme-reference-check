---
description: "Open items of gateway."
tags: [todo, gateway]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: gateway

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Use or remove `switch_after_s` | `models.yaml` sets `switch_after_s` for chains `"1"` and `"2"`. `src/config/schema.py` line 59 reads the field, but `Gateway.call` in `door.py` never uses it. A slow first model uses the full 10 s deadline | owner |
