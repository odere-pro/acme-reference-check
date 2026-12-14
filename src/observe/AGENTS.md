---
description: "Guide to the observe feature: the app log and the traces, with names, IDs, codes, counts and times only."
tags: [agents, src]
timestamp: 2026-12-10T01:59:58Z
---

# observe

**Bottom line:** `observe` writes the app log as one JSON line for each event on stderr, and sets up the traces. A log line or a span holds names, IDs, codes, counts and times. It never holds referral text or record text.

## Why

An operator must see each model call, each fallback to the local model and each failed audit write. No patient content goes in the log (hard rule 4). The audit line tells what a check did. The log tells how the app ran. This feature serves R-M10.

`observe` is a module of the operations layer of architecture decision record (ADR) [0013](../../docs/adr/0013-operations-layer.md). It imports only the standard library and `opentelemetry`, and no package of this app. Thus a different project can copy this folder and give it a mapping.

## How

| File | What it holds |
|---|---|
| `log.py` | `event`, `setup_logging`, the JSON format, the token pattern and the closed value check |
| `trace.py` | `setup_tracing`: a console exporter when `REFGAP_TRACE=console` |
| `metrics.py` | `MetricRow`, `setup_metrics` and `stop_metrics`: a console meter that `event()` feeds through a table that the app gives |
| `step.py` | `model_step`: the `model_step` span, the timer and the `model_call` event around one model call |
| `config.py` | `ObserveConfig`: a frozen dataclass with `from_mapping(mapping)` and the checks of the level and the trace mode |
| `codes.py` | The code strings of `observe` |
| `errors.py` | The plain error classes. Each class has its code string in `code` |
| `__init__.py` | The public names. Import from `observe` |
| `src/observe/tests/` | The tests of the log, the traces and the configuration |

- **Imports:** the import-linter contract "observe imports no package of this app" in `make lint-layers` stops a change that imports a package of this app.
- **Codes:** `src/pipeline/tests/test_operations.py` proves that each code in `codes.py` is a member of `kernel.Code`. The entry points convert the string with `Code(error.code)` before the lookup in their exit table.
- **Token pattern:** `log.py` has its own copy of the audit token pattern. The same test proves that the 2 patterns are equal.
- **Configuration:** `observe` reads no environment variable and no file. `config` reads the environment and gives the values to `setup_logging` and `setup_tracing`.
- **Values:** a field value is a token of the audit pattern, a number, a flag or null. A value with a space or free text raises `LogFieldError`.
- **Level:** `REFGAP_LOG_LEVEL` is `debug`, `info`, `warning` or `error`. The default is `info`. Another value stops the start with `bad_log_level`.
- **Traces:** `REFGAP_TRACE=console` prints each span to stderr. Without it, no span leaves the process. Another value stops the start with `bad_trace_mode`.
- **Metrics:** `REFGAP_METRICS=console` prints the metrics to stderr when the run ends. Without it, no metric leaves the process. Another value stops the start with `bad_metrics_mode`. The app gives the table, so `observe` knows no event name of this app.
- **Model step:** `model_step(tracer, model, route, call, faults, clock)` runs `call` in one span. It writes one `model_call` event with the time in ms and the outcome. A fault of the `faults` list gives its `code` as the outcome. A different fault keeps `ok`.
- **Events:** `observe` writes 5 events: `app_start`, `model_call`, `model_fallback`, `check_done` and `audit_write_failed`. The API adds the event `unauthorized` through `event()`.
- **Event fields:**
  - `app_start` has the route, the model and the fallback model of the run.
  - `model_fallback` has the 2 models and the fault code.
  - `check_done` and the audit line share one random `request_id`.
- **Run:** `uv run pytest src/observe -q`.
- **Docs:** [docs/usage.md](../../docs/usage.md) and [docs/dx.md](../../docs/dx.md).
