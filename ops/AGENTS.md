---
description: "Guide to the ops folder: the Prometheus alert rules of the runbook alarms."
tags: [agents, ops, runbook]
timestamp: 2026-12-15T01:00:16Z
---

# ops

**Bottom line:** `ops/alerts.yaml` holds one Prometheus alert rule for each alarm of the runbook that reads a metric of the code. Each rule has the severity and the receiver of its alarm and names the incident path of the runbook.

## Why

An alarm that no rule reads does not start the incident path (NIS2-04, R-M10). The rules must stay equal to the alert table of [docs/runbook.md](../docs/runbook.md) and to the metrics that the code emits. A test checks both.

## How

| File | What it holds |
|---|---|
| `alerts.yaml` | The alert rules, in the rule file format of Prometheus |
| `tests/test_alerts.py` | The checks of the rules against the runbook table and the metric table of the code |

- **Source of the metrics:** the OpenTelemetry Protocol (OTLP) meter of `src/observe/metrics.py` with the table `METRICS_TABLE` of `src/pipeline/meters.py`. The rules read the counter `refgap.check_done`, its sum `refgap.check_done.n_findings` and its histogram `refgap.check_done.latency_ms`.
- **Names:** the rules use the default OTLP translation of Prometheus. A dot becomes an underscore, a counter gets `_total`, and the histogram in ms gets `_milliseconds_bucket`. A collector with another translation needs other names.
- **Labels:** `severity` is the severity of the runbook in lower case. `receiver` is the receiver of the runbook. The operations team maps each receiver to a person or a rota in Alertmanager.
- **Findings per check:** the sum `n_findings` grows only when a check has findings. After a restart with no findings the series does not exist, so the rule gives no alert for a fall to 0 in that week.
- **Expected sources:** the daily probe and the return rate have no metric in the code, so they have no rule. `src/observe/TODO.md` has the open item.
- **Versions:** the rule "Versions in use" names the checklist version, the prompt version and the production model of this release. The test fails when the code has a new version and the rule does not.
- **Test:** `uv run pytest ops -q` (R-M10). A change to the alert table of the runbook or to `METRICS_TABLE` needs a change here.
