---
description: "Open items of observe."
tags: [todo, src]
timestamp: 2026-12-10T01:59:58Z
---

# TODO: observe

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add an OTLP exporter | Traces print to the console only. A backend needs `opentelemetry-exporter-otlp`, turned on by `OTEL_EXPORTER_OTLP_ENDPOINT` and off by default. The package is a new supplier, so it needs a NIS2 supplier review and a lock file review | owner |
| Add metrics and alerts | No counter of the degraded rate, the fault codes or the latency exists. The API `TODO.md` lists the missing alert to the incident process | owner |
