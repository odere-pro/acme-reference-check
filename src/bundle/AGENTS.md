---
description: "Guide to the bundle feature, which reads a synthetic FHIR bundle into one Referral."
tags: [agents, bundle]
timestamp: 2026-12-08T19:58:41Z
---

# bundle

**Bottom line:** `bundle` turns one FHIR R4 bundle into one `Referral`. A bad bundle gives the code `bad_bundle` and no file text.

## Why

The rest of the check needs typed facts, not raw JSON. This feature serves R-M1: the bundle loads into one referral, or the check fails with a code.

## How

| File | What it holds |
|---|---|
| `__init__.py` | The public names of `bundle.model` only: `Referral`, `Medication`, `Lab`. Thus `import bundle` does not load `fhir`. |
| `model.py` | The domain types `Referral`, `Medication` and `Lab`. It is in the core, and it imports no FHIR library. |
| `adapter.py` | The reader at the boundary. It validates the bundle with `fhir.resources` and builds the `Referral`. |
| `tests/test_bundle.py` | The tests of the reader. |

- **Reads:** exactly one `ServiceRequest` (ID, `authoredOn`, note text) and exactly one `Patient` (names, identifiers, phones, addresses). Each `MedicationStatement` gives text and status. Each `Observation` code gives a lab code and a date.
- **Gives:** a `Referral`. Its `identity` is a `privacy.Identity`. `pipeline`, `cli` and `api` import `load_bundle`, `read_bundle`, `BadBundle` and `BAD_BUNDLE` from `bundle.adapter`. `make lint-layers` stops a core import of `bundle.adapter` or of `fhir`, and an import of `bundle.adapter` in `bundle/__init__.py` (architecture decision record (ADR) 0003).
- **Rules:** raise `BadBundle` for bad JSON, a missing file, or a wrong count of `ServiceRequest` or `Patient`. A `ServiceRequest` with no `authoredOn` also gives `BadBundle` (`read_bundle` in `adapter.py`). The error holds only the code.
- **Dates:** `authoredOn` and each lab `effectiveDateTime` become a date in UTC. A dateTime changes to UTC before the code takes the date. A partial date, such as "2026-12" or "2026", gives `BadBundle`.
- **Run:** `make test`: runs the tests of this folder.
- **Tests:** `src/bundle/tests/test_bundle.py`: R-M1, with synthetic bundles from `data/synthetic/`.
- **Docs:** `docs/system-design.md` and `docs/test-plan.md`.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `adapter.py` | module | Read a FHIR R4 bundle into one `Referral`. A bad bundle gives the code `bad_bundle` and no file text. |
| `adapter.py` | `read_bundle` | Parse the bundle JSON. It needs exactly one ServiceRequest and one Patient. |
