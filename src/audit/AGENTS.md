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
| `line.py` | The closed schema `AuditEvent`, the `AuditLine`, the key and hash helpers, `write_line`. |
| `src/audit/tests/test_audit.py` | The tests of the line. |

- **Fields:** `ts`, `request_id`, `user`, `patient_ref`, `rules`, `prompt`, `model`, `route`, `degraded`, `n_findings`, `latency_ms`, `in_hash`, `out_hash`, `result`. `AUDIT_FIELDS` lists them.
- **Values:** an ID, a code, a count, a hash or a time. `patient_ref` is a keyed hash (HMAC) made with the key from `AUDIT_HMAC_KEY`. A bad value raises `AuditFieldError`.
- **Rules:** the schema forbids extra fields. A missing key raises `AuditKeyMissing`, which has exit code 3.
- **Run:** `make test`: runs the tests of this folder.
- **Tests:** `src/audit/tests/test_audit.py`: R-M10.
- **Docs:** `docs/system-design.md` and `docs/guardrails.md`.
