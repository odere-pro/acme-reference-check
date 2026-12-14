---
description: "The proposed decision to add a key ID to the audit line, so that the audit key can change."
tags: [adr, docs]
timestamp: 2026-12-14T19:28:03Z
---

# ADR 0020: a key ID in the audit line

**Bottom line:** the variable `AUDIT_HMAC_KEY_ID` names the audit key. Each audit line holds the field `key_id`. A reader can then join the lines of one patient across a change of the key. The new field changes the eval code hash.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14 |
| Requirement | R-M10 |
| Source | `src/audit/line.py`, `src/config/settings.py`, `src/pipeline/trail.py`, `devkit.toml`, `eval/evaltask/stamp.py`, [ADR 0011](0011-configuration.md) |

## Context

- `patient_ref_hash` in `src/audit/line.py` gives a hash-based message authentication code (HMAC) of the patient reference with one key, `AUDIT_HMAC_KEY`.
- The audit line has 14 fields (`audit_fields` in `devkit.toml`). No field names the key.
- A new key gives a new hash for the same patient. Then the lines before and after the change do not join. The target product joins the EHR AuditEvent by this hash.
- `src/api/TODO.md` says that no rotation exists.
- `src/audit/line.py` is in the eval code hash of `eval/evaltask/stamp.py`.

## Options

1. **No rotation.** The key never changes. A leaked key then stays in use.
2. **A key ID in the audit line.** `AUDIT_HMAC_KEY_ID` names the key. Each line holds `key_id`. A reader with the 2 keys can join the lines.
3. **2 hashes in each line for a time.** Each line holds the hash with the old key and the hash with the new key. This doubles a field and keeps the old key in the service.

## Decision

Option 2. The code will obey these rules:

- `Settings` reads `AUDIT_HMAC_KEY_ID` one time at the start ([ADR 0011](0011-configuration.md)).
- No key ID stops the start with `audit_key_missing`. The exit code does not change.
- The key ID is a token. The schema of the audit line checks it.
- `AuditEvent` gets the field `key_id`. The audit line then has 15 fields. `audit_fields` in `devkit.toml` and each table of the audit line list `key_id`.
- `pipeline/trail.py` writes the key ID of the key that made the hash.
- The service holds one key at a time. A change of key needs a restart, because the service reads the key at the start only.

## Consequences

- An operator can change the audit key. The lines of one patient still join by `key_id` and the hash.
- The new field changes `src/audit/line.py`, so the eval code hash changes. The owner runs `make eval` again.
- The regulation check reads `audit_fields`. `make regcheck REG=all` must pass after the change.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| Each line holds the key ID | `src/audit/tests/test_key_id.py` in `make test` | A line has no `key_id` |
| 2 keys give 2 hashes and 2 key IDs | `src/pipeline/tests/test_key_id_trail.py` in `make test` | 2 keys give the same `key_id` |
| No key ID stops the start | `src/audit/tests/test_key_id.py` in `make test` | The start passes with no `AUDIT_HMAC_KEY_ID` |
| The audit fields are declared | `make regcheck REG=all` | `devkit.toml` and `AuditEvent` list different fields |

The change of plan card C8 builds this record:

- `AuditKey` and `audit_key(value, key_id)` in `src/audit/line.py`. The field `key_id` in `AuditEvent` and `AuditLine`.
- `Settings.audit_key_id` in `src/config/settings.py`. `pipeline/trail.py` writes the key ID of the key that made the hash.
- `audit_fields` in `devkit.toml`, `.env.example`, `docs/usage.md` and the audit table of `docs/system-design.md`.
- The tests `src/audit/tests/test_key_id.py` and `src/pipeline/tests/test_key_id_trail.py`.
