---
description: "The composition root of one check and the output contract."
tags: [agents, pipeline]
timestamp: 2026-12-08T20:14:51Z
---

# pipeline

**Bottom line:** `pipeline` wires the steps of one check and defines the output. An entry point builds the `Deps` and the `Trail` and calls only `pipeline.service`.

## Why

Code decides the facts and the model only finds text. One place holds that order. It serves R-M8: one finding per checklist element, with versions and the `degraded` flag.

## How

| File | What it holds |
|---|---|
| `service.py` | `run`, the one flow of a check for each entry point: load, check, audit line, then `Outcome`. `end_state` gives the `CheckState` of a check |
| `wiring.py` | `check`, `run_check`, `Deps` and `Checked` |
| `contract.py` | `Output` and `Versions`, closed and frozen models, and `render`: the one text form of the output |
| `meters.py` | `METRICS_TABLE`: for each log event, the counter labels and the histogram field. A test proves that each event in the code has one row |
| `trail.py` | `check_line` and `failure_line`: the audit line of a check. `write_audit` writes it, and `service.py` calls it in a `finally` block (HSLF-02). It holds IDs, codes, counts, hashes and times, never free text |

- **Rules:** a model fault gives the rules-only result with `degraded: true` and route `rules_only`.
- **Rules:** `RETRY_TABLE` in `wiring.py` gives the retry of each code (ADR [0014](../../docs/adr/0014-resilience-policy.md)). `bad_schema` retries at once. `model_error` retries after a backoff and writes the event `model_retry`. Each other code stops the retry, also `circuit_open`. The policy comes from `models.yaml` and all tries stay inside the limit of 10 s.
- **Rules:** each model call goes through the breaker of its model in `Deps.breakers`. `time_out` and `model_error` count as faults. An open breaker skips the model with the code `circuit_open`, and the chain goes to the fallback. Each breaker set calls `breaker_event` in `wiring.py`, which writes `breaker_open` (WARNING) or `breaker_closed` (INFO) with the model name.
- **Rules:** a setup fault (`key_missing`, `model_auth_error`, `model_not_found`) stops the chain at once. It has no retry, it is not a breaker fault and it goes to the audit line. A setup fault does not go to the fallback, so an eval run never measures a different model in secret (R-M10).
- **Rules:** a catch-all handler writes the event `check_error` at the error level with the field `error_type`, the name of the error class. It never writes the error message.
- **Rules:** an empty referral text skips the model. The route is `none` and each rule finding is `missing`.
- **Rules:** only an entry point imports `pipeline`, and only `pipeline.service`. `Deps` holds loaded objects and the client factory, never a path.
- **Run:** `uv run refgap check <bundle>`: prints the `Output` JSON.
- **Tests:** `src/pipeline/tests/`: the output of one bundle, and each feature is a top-level package.
- **Docs:** `docs/system-design.md`, `spec/02-compiled-spec.md`.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `service.py` | `run` | The output goes out only after its audit line is written. A failed audit write gives no output. A check that stops half way still writes its audit line. |
| `service.py` | `_unknown` | An unknown fault logs the error class name, never the message, and gives `error`. |
| `service.py` | `failed` | An error outside the check logs its class name and writes one `error` audit line. |
| `trail.py` | module | An audit line holds IDs, codes, counts, hashes and times. It holds no free text. |
| `trail.py` | `record` | Write the audit line, then log the check with the same random check ID. A failed write is logged and raised. |
| `wiring.py` | `preflight` | Before the first check: the selected model is listed and its route key is set. |
| `wiring.py` | `_classify` | A bad schema retries at once. A model error retries after a backoff. Each other fault stops the retry. |
| `wiring.py` | `_extract` | Each attempt of the chain gets its budget inside the one limit. A refusal or a setup fault stops. A fault goes to the next. |
| `wiring.py` | `check` | Run one check on a loaded referral. A model fault gives the rules-only result with `degraded: true`. |
