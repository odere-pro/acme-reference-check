---
description: "Guide to the audit feature, which writes one audit line for each check."
tags: [agents, audit]
timestamp: 2026-12-08T15:45:08Z
---

# audit

**Bottom line:** `audit` writes one JSON line for each check. The line holds no referral text and no record text.

## Why

A reviewer must see who ran a check and what it did, with no patient content in the log. This feature serves R-M10.

## How

| File | What it holds |
|---|---|
| `__init__.py` | The public names. |
| `line.py` | The closed schema `AuditEvent`, the `AuditLine`, the key and hash helpers, `write_line`, `FileAuditSink` and `DailyAuditSink`, the real adapters of the port, and `audit_sink`, which picks one. |
| `ports.py` | The `AuditSink` port: one method, `write(line)`. |
| `fakes.py` | `MemoryAuditSink`, the fake for tests. With `broken=True` it raises `AuditWriteFailed`. |
| `tests/test_audit.py` | The tests of the line. |
| `tests/test_daily_file.py` | The tests of `DailyAuditSink`: one file for each UTC day, read by its owner only. |
| `tests/test_key_id.py` | The tests of the key ID in the audit key and in each line. |
| `tests/test_sink_contract.py` | The contract test. It runs the same assertions on `FileAuditSink`, `DailyAuditSink` and `MemoryAuditSink`. |

- **Fields:** `ts`, `request_id`, `user`, `patient_ref`, `key_id`, `rules`, `prompt`, `model`, `route`, `degraded`, `n_findings`, `latency_ms`, `in_hash`, `out_hash`, `result`. `AUDIT_FIELDS` lists them.
- **Values:** an ID, a code, a count, a hash or a time. `patient_ref` is a keyed hash (HMAC) made with the key from `AUDIT_HMAC_KEY`. `key_id` is the ID of that key, from `AUDIT_HMAC_KEY_ID` ([ADR 0020](../../docs/adr/0020-audit-key-id.md)). A bad value raises `AuditFieldError`, a `CodedError` with the code `audit_bad_field`.
- **Port:** `pipeline.trail.record` writes through an `AuditSink`. `cli` and `api` give it the sink of `audit_sink`. A failed write raises `AuditWriteFailed`, which has exit code 4 (architecture decision record (ADR) [0008](../../docs/adr/0008-ports-and-fakes.md)).
- **Rules:** the schema forbids extra fields. A missing key or a key with fewer than `MIN_KEY_CHARS` (16) characters raises `AuditKeyMissing`, which has exit code 3.
- **Daily file:** with no path, `audit_sink` gives `DailyAuditSink`. It writes each line to `out/audit-<day>.jsonl`, with the UTC day of `ts`. An explicit path gives `FileAuditSink` with one file ([ADR 0021](../../docs/adr/0021-daily-audit-file.md)).
- **File mode:** `write_line` makes a new audit file with mode 0600, so only its owner can read it. It does not change the mode of a file that exists.
- **Check ID:** each audit line gets a new random `request_id`, also for a bad bundle. The `X-Request-ID` header and the `check_done` log event use the same ID. Two checks of one bundle get two IDs.
- **Result codes:** `result` is a closed list. A new code raises `AuditFieldError`, so add it to the list in `line.py` first. A change to the list needs a new eval run, because `line.py` is inside the eval code hash.

| `result` | When |
|---|---|
| `ok` | The check gave a result. `degraded` can still be true for an empty text |
| `pii_refused` | The gateway found personal data in the masked text |
| `time_out` | The model passed its time |
| `model_error` | The model gave an error |
| `model_auth_error` | The model host refused the key (401 or 403) |
| `model_not_found` | The model host does not know the model (404) |
| `circuit_open` | The breaker of the model is open, so the check skipped the model |
| `model_busy` | The cap of live model threads was full, so the check skipped the model |
| `bad_schema` | The answer did not match the closed schema after the retries |
| `host_refused` | A model host is not in the route list |
| `bad_bundle` | The bundle is not a valid FHIR bundle |
| `unsupported_media_type` | The API refused the body because its content type is not JSON (415) |
| `body_too_large` | The API refused the body because it is too large (413) |
| `bad_checklist` | The checklist file is not valid |
| `bad_config` | The models file is not valid, the route is unknown, or the model is not listed on its route |
| `model_missing` | No model is given, and the route has no `default_model` |
| `model_not_evaluated` | The model of a route that is not `ollama` has no eval record of its id with `result: pass` on the current prompt version |
| `key_missing` | The route of the selected model has no key in the environment, at the start or at call time |
| `error` | An unknown fault. Read the log of the same `request_id` |

- **Fail closed:** `write_line` raises `AuditWriteFailed` when it cannot write. `pipeline.service.run` then gives no output. The CLI exits 4, and the API answers 503 `audit_unavailable`.
- **Run:** `make test`: runs the tests of this folder.
- **Tests:** `src/audit/tests/test_audit.py`: R-M10.
- **Docs:** `docs/system-design.md` and `docs/guardrails.md`.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `__init__.py` | module | The audit line of each check. It holds no referral text and no record text. |
| `line.py` | module | One audit line per check. IDs, codes, counts, hashes and times only: no free text. |
| `line.py` | `audit_key` | The HMAC key from the environment. It has no default value and 16 characters or more. |
| `line.py` | `write_line` | A new audit file has mode 0600. |
| `line.py` | `write_line` | A check whose audit line cannot be written fails closed: the caller gets no result. |
