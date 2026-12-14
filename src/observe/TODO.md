---
description: "Open items of observe."
tags: [todo, src, observe]
timestamp: 2026-12-10T01:59:58Z
---

# TODO: observe

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Add an OTLP exporter | Traces print to the console only. A backend needs `opentelemetry-exporter-otlp`, turned on by `OTEL_EXPORTER_OTLP_ENDPOINT` and off by default. The package is a new supplier, so it needs a NIS2 supplier review and a lock file review | owner |
| Add alerts on the metrics | The counters and the histograms exist since card C1, but no alert reads them. [docs/runbook.md](../../docs/runbook.md) gives the threshold, the severity and the receiver of each alarm. The alert rules are not built, and the receivers are `[Assumption]` | owner |
