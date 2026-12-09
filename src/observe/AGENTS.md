---
description: "Guide to the observe feature: the app log and the traces, with names, IDs, codes, counts and times only."
tags: [agents, src, observe]
timestamp: 2026-12-10T01:59:58Z
---

# observe

**Bottom line:** `observe` writes the app log as one JSON line for each event on stderr. It sets up the traces and the metrics, and wraps one model call in `model_step`. A log line or a span holds names, IDs, codes, counts and times. It never holds referral text or record text.

## Why

An operator must see each model call, each fallback to the local model and each failed audit write. No patient content goes in the log (hard rule 4). The audit line tells what a check did. The log tells how the app ran. This feature serves R-M10.

`observe` is a module of the operations layer of architecture decision record (ADR) [0013](../../docs/adr/0013-operations-layer.md). It imports only the standard library and `opentelemetry`, and no package of this app. Thus a different project can copy this folder and give it a mapping.

## How

| File | What it holds |
|---|---|
| `log.py` | `event`, `setup_logging`, the JSON format, the token pattern and the closed value check |
| `trace.py` | `setup_tracing`: a console exporter when `REFGAP_TRACE=console`, an OTLP/HTTP exporter when `REFGAP_TRACE=otlp` |
| `metrics.py` | `MetricRow`, `setup_metrics` and `stop_metrics`: a console or OTLP/HTTP meter that `event()` feeds through a table that the app gives |
| `step.py` | `model_step`: the `model_step` span, the timer and the `model_call` event around one model call |
| `config.py` | `ObserveConfig`: a frozen dataclass with `from_mapping(mapping)` and the checks of the level, the modes and the OTLP endpoint |
| `codes.py` | The code strings of `observe` |
| `errors.py` | The plain error classes. Each class has its code string in `code` |
| `__init__.py` | The public names. Import from `observe` |
| `tests/` | The tests of the log, the traces, the metrics, the model step and the configuration |

- **Imports:** the import-linter contract "observe imports no package of this app" in `make lint-layers` stops a change that imports a package of this app.
- **Codes:** `src/pipeline/tests/test_operations.py` proves that each code in `codes.py` is a member of `kernel.Code`. The entry points convert the string with `Code(error.code)` before the search in their exit table.
- **Token pattern:** `log.py` has its own copy of the audit token pattern. The same test proves that the 2 patterns are equal.
- **Configuration:** `observe` reads no environment variable and no file. `config` reads the environment and gives the values to `setup_logging` and `setup_tracing`.
- **Values:** a field value is a token of the audit pattern, a number, a flag or null. A value with a space or free text raises `LogFieldError`.
- **Level:** `REFGAP_LOG_LEVEL` is `debug`, `info`, `warning` or `error`. The default is `info`. Another value stops the start with `bad_log_level`.
- **Traces:** `REFGAP_TRACE=console` prints each span to stderr. `REFGAP_TRACE=otlp` sends each span to the collector. Without a mode, no span leaves the process. Another value stops the start with `bad_trace_mode`.
- **Metrics:** `REFGAP_METRICS=console` prints the metrics to stderr when the run ends. `REFGAP_METRICS=otlp` sends them to the collector. Without a mode, no metric leaves the process. Another value stops the start with `bad_metrics_mode`. The app gives the table, so `observe` knows no event name of this app.
- **OpenTelemetry Protocol (OTLP):** the mode `otlp` needs the endpoint. `config` reads `OTEL_EXPORTER_OTLP_ENDPOINT` and gives it to `setup_tracing` and `setup_metrics` as `endpoint`. Without it, the start stops with `bad_trace_mode` or `bad_metrics_mode`.
- **Model step:** `model_step(tracer, model, route, call, faults, clock, counts)` runs `call` in one span. It writes one `model_call` event with the time in ms, the outcome and the token counts `in_tokens` and `out_tokens`. `counts` reads the counts from the answer. A fault gives 0. A fault of the `faults` list gives its `code` as the outcome. A different fault keeps `ok`.
- **Events:** `observe` writes 5 events: `app_start`, `model_call`, `model_fallback`, `check_done` and `audit_write_failed`. The API adds the events `unauthorized` and `rate_limited` through `event()`. `pipeline.service` adds `check_error` with the error class name only. The pipeline adds `model_retry`, `breaker_open` and `breaker_closed`.
- **Event levels:** an event that tells of an outage uses WARNING: `model_retry`, `model_fallback`, `breaker_open`, `audit_write_failed`, `unauthorized` and `rate_limited`. Thus `REFGAP_LOG_LEVEL=warning` keeps them. `check_error` uses the error (ERROR) level. The other events use the information (INFO) level, also `breaker_closed`.
- **Event fields:**
  - `app_start` has the route, the model and the fallback model of the run.
  - `model_fallback` has the 2 models and the fault code.
  - `breaker_open` and `breaker_closed` have the model name only.
  - `check_done` and the audit line share one random `request_id`.
- **Run:** `uv run pytest src/observe -q`.
- **Docs:** [docs/usage.md](../../docs/usage.md) and [docs/dx.md](../../docs/dx.md).

- **Patterns:** [docs/patterns.md](../../docs/patterns.md) gives the patterns of this module, their gates and the steps to extend them.

### Reuse in another project

Copy the folder `src/observe/` to the source root of the other project. Card D1 proved that the copy imports and passes its tests with no other package of this app on the path.

1. Copy the 8 `.py` files and the folder `tests/`. Leave out `AGENTS.md` and `TODO.md`, or write new ones.
2. Add 2 third-party libraries: `opentelemetry-sdk` and `opentelemetry-exporter-otlp-proto-http`. This app pins version 1.45.3 of each. The tests also use `pytest`.
3. Register the test mark `req` in the `pytest` configuration, or remove the marks.
4. Build the configuration from a mapping: `ObserveConfig.from_mapping({"log_level": "info", "trace_mode": "", "metrics_mode": "", "otlp_endpoint": ""})`. Give its values to `setup_logging`, `setup_tracing` and `setup_metrics`.
5. Give the metrics table: a mapping from each event name to a `MetricRow(labels, histogram)`. An event with no row gives no metric.
6. Give `model_step` a `Tracer` from `opentelemetry`, the tuple of fault classes and, in a test, a fixed clock function.
7. Map each code of `codes.py` to a code of the host app: `bad_log_level`, `bad_trace_mode`, `bad_metrics_mode` and `log_bad_field`.

- **Token pattern:** `log.py` has its own token pattern. If the host app has an audit pattern, add a test that the 2 patterns are equal.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `__init__.py` | module | The app log and the traces. They hold names, IDs, codes, counts and times, never referral or record text. |
| `log.py` | module | A log line holds an event name, IDs, codes, counts and flags. It holds no referral text and no record text. |
| `trace.py` | module | Traces hold span names, model names, routes, times and codes. They never hold a prompt or an answer. |
