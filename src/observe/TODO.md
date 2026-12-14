---
description: "Open items of observe."
tags: [todo, src]
timestamp: 2026-12-10T01:59:58Z
---

# TODO: observe

**Bottom line:** 3 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add an OTLP exporter | Traces print to the console only. A backend needs `opentelemetry-exporter-otlp`, turned on by `OTEL_EXPORTER_OTLP_ENDPOINT` and off by default. The package is a new supplier, so it needs a NIS2 supplier review and a lock file review | owner |
| Add metrics and alerts | No counter of the degraded rate, the fault codes or the latency exists. The API `TODO.md` lists the missing alert to the incident process | owner |
| Forbid the indirect imports of `observe` from the core | The core contract forbids only direct imports. `extract.step` imports `gateway`, and `gateway` imports `observe`. Card B4 moves the span and the event out of the gateway | card B3 |
