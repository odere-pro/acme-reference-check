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
| `trail.py` | `check_line` and `failure_line`: the audit line of a check. It holds IDs, codes, counts, hashes and times, never free text |

- **Rules:** a model fault gives the rules-only result with `degraded: true` and route `rules_only`.
- **Rules:** `RETRY_TABLE` in `wiring.py` gives the retry of each code (ADR [0014](../../docs/adr/0014-resilience-policy.md)). `bad_schema` retries at once. `model_error` retries after a backoff and writes the event `model_retry`. Each other code stops the retry, also `circuit_open`. The policy comes from `models.yaml` and all tries stay inside the limit of 10 s.
- **Rules:** each model call goes through the breaker of its model in `Deps.breakers`. `time_out` and `model_error` count as faults. An open breaker skips the model with the code `circuit_open`, and the chain goes to the fallback.
- **Rules:** an empty referral text skips the model. The route is `none` and each rule finding is `missing`.
- **Rules:** only an entry point imports `pipeline`, and only `pipeline.service`. `Deps` holds loaded objects and the client factory, never a path.
- **Run:** `uv run refgap check <bundle>`: prints the `Output` JSON.
- **Tests:** `src/pipeline/tests/`: the output of one bundle, and each feature is a top-level package.
- **Docs:** `docs/system-design.md`, `spec/02-compiled-spec.md`.
