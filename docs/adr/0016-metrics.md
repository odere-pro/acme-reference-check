---
description: "The decision on metrics: an OpenTelemetry meter that the log event feeds through one table, with labels that are tokens only."
tags: [adr, docs]
timestamp: 2026-12-14T09:59:05Z
---

# ADR 0016: metrics from the log event through one table

**Bottom line:** the `observe` module will give metrics from an OpenTelemetry meter. Only `event()` will feed the meter, through one table. Each metric label will be a token. No metric will hold referral text or record text.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14 |
| Requirement | R-M10 |
| Source | `src/observe/log.py`, `src/observe/metrics.py`, `src/observe/trace.py`, `src/config/settings.py`, [ADR 0011](0011-configuration.md) |

## Context

- The app writes log events and traces with codes only (hard rule 4).
- The app has no metrics. A count of faults, retries or refused requests needs a search through the logs.
- Architecture decision records (ADR) [0014](0014-resilience-policy.md) and [0015](0015-api-access.md) add events that need a count.

## Options

1. **No metrics.** The owner counts events in the logs.
2. **A metric call at each call site.** Each feature calls a counter. The call sites can drift from the log events.
3. **Metrics from `event()` through one table.** The table maps an event name to its counter labels and its histogram field. No new call site.

## Decision

Option 3. The code will obey these rules:

- `observe/metrics.py` holds the meter and the row type of the table. The table of this app is in `pipeline/meters.py`, because an event name is app glue ([ADR 0013](0013-operations-layer.md), rule 4).
- Each row of the table maps one event name to its counter labels and, as an option, one histogram field.
- `event()` feeds the meter. No other code calls the meter.
- A label value must obey the same token check as a log field. A label with free text raises an error.
- `REFGAP_METRICS` sets the mode: `console`, `otlp` or empty. It works the same way as `REFGAP_TRACE`. The default is empty, so no metric leaves the process.
- The mode `otlp` sends the metrics to an OpenTelemetry collector over the OpenTelemetry Protocol (OTLP) on HTTP. It needs `OTEL_EXPORTER_OTLP_ENDPOINT`. `Settings.from_env()` reads the endpoint, and `observe` gets it as a value. Without the endpoint, the start stops with `bad_metrics_mode` or `bad_trace_mode`.
- `Settings.from_env()` reads `REFGAP_METRICS` ([ADR 0011](0011-configuration.md)). A bad value stops the start with the code `bad_metrics_mode`.

## Consequences

- A new log event needs a row in the table.
- A count of retries, open breakers and refused requests comes from the meter.
- A metric cannot hold free text, because each label passes the token check.
- A backend can read the counters only when the owner sets `otlp` and an endpoint. The collector host is a new network destination, so the owner adds it to the allowlist of the deployment.
- The package `opentelemetry-exporter-otlp-proto-http` is a new supplier (NIS2). It sends only the metric names, the token labels, the counts, the times and the `service.name` resource.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| Each event has a row | A test in `make test` | An event name in the code has no row in the table |
| A label is a token | A test in `make test` | A label with free text does not raise |
| No content in metrics | A test in the style of H6 in `make test` | The metric output holds a word of the referral text |
| A bad mode stops the start | A test in `make test` | A bad `REFGAP_METRICS` value does not stop the start |
| `otlp` needs an endpoint | A test in `make test` | `otlp` with no endpoint does not stop the start, or the reader does not hold the OTLP exporter |

Card C1 added `metrics.py`, the table, the setting and the 4 tests, and set this ADR to Accepted. Card C10 added the mode `otlp` and its tests in `src/observe/tests/test_otlp.py`. The tests are in `src/observe/tests/test_metrics.py`, `src/pipeline/tests/test_metrics_table.py` and `src/cli/tests/test_cli.py`.

**Reviewer checks:** the reviewer checks that a new label value comes from a closed list or a code.
