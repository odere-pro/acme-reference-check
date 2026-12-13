---
description: "Guide to the observe feature: the app log and the traces, with names, IDs, codes, counts and times only."
tags: [agents, src]
timestamp: 2026-12-10T01:59:58Z
---

# observe

**Bottom line:** `observe` writes the app log as one JSON line for each event on stderr, and sets up the traces. A log line or a span holds names, IDs, codes, counts and times. It never holds referral text or record text.

## Why

An operator must see each model call, each fallback to the local model and each failed audit write. No patient content goes in the log (hard rule 4). The audit line tells what a check did. The log tells how the app ran. This feature serves R-M10.

## How

| File | What it holds |
|---|---|
| `log.py` | `event`, `setup_logging`, the JSON format and the closed value check |
| `trace.py` | `setup_tracing`: a console exporter when `REFGAP_TRACE=console` |
| `__init__.py` | The public names. Import from `observe` |
| `src/observe/tests/test_observe.py` | The tests of the log and the traces |

- **Values:** a field value is a token of the audit pattern, a number, a flag or null. A value with a space or free text raises `LogFieldError`.
- **Level:** `REFGAP_LOG_LEVEL` is `debug`, `info`, `warning` or `error`. The default is `info`. Another value stops the start with `bad_log_level`.
- **Traces:** `REFGAP_TRACE=console` prints each span to stderr. Without it, no span leaves the process. Another value stops the start with `bad_trace_mode`.
- **Events:** `app_start`, `model_call`, `model_fallback`, `check_done` and `audit_write_failed`. `app_start` has the route, the model and the fallback model of the run. `model_fallback` has the 2 models and the fault code. `check_done` and the audit line share one random `request_id`.
- **Run:** `uv run pytest src/observe -q`.
- **Docs:** [docs/usage.md](../../docs/usage.md) and [docs/dx.md](../../docs/dx.md).
