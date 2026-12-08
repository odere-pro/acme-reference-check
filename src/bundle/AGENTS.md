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
| `__init__.py` | The public names: `Referral`, `Medication`, `Lab`, `BadBundle`, `BAD_BUNDLE`, `load_bundle`, `read_bundle`. |
| `adapter.py` | The reader. It validates the bundle with `fhir.resources` and builds the `Referral`. |
| `src/bundle/tests/test_bundle.py` | The tests of the reader. |

- **Reads:** exactly one `ServiceRequest` (ID, `authoredOn`, note text) and exactly one `Patient` (names, identifiers, phones, addresses). Each `MedicationStatement` gives text and status. Each `Observation` code gives a lab code and a date.
- **Gives:** a `Referral`. Its `identity` is a `privacy.Identity`. `cli` calls `load_bundle`. `rules` and `pipeline` use the `Referral`.
- **Rules:** raise `BadBundle` for bad JSON, a missing file, or a wrong count of `ServiceRequest` or `Patient`. The error holds only the code.
- **Run:** `make test`: runs the tests of this folder.
- **Tests:** `src/bundle/tests/test_bundle.py`: R-M1, with synthetic bundles from `data/synthetic/`.
- **Docs:** `docs/system-design.md` and `docs/test-plan.md`.
