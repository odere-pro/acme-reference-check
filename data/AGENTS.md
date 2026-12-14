---
description: "Data folder of the referral check: the 20 synthetic FHIR bundles and the test that checks them."
tags: [agents, data]
timestamp: 2026-12-08T15:23:51Z
---

# data

**Bottom line:** synthetic data only. Never add real patient data, a real name, a real identity number or a real address.

## Why

The eval cases and the tests need referral bundles that carry no real person. Requirement R-M11 needs a fixed set of 20 cases.

## How

| File | What it holds |
|---|---|
| `synthetic/bundle-01.json` to `synthetic/bundle-20.json` | 20 FHIR R4B bundles; the two digits are the case number |
| `data/tests/test_data.py` | The checks of the data set |

- **Rules:** do not change a file in `synthetic/`. The frozen hash in `eval/test.sha256` covers the test cases of `eval/cases.yaml`: `held_out_digest` hashes their IDs, tags, labels and bundle paths. It does not hash the bundle bytes, so a change in a file of `synthetic/` does not change the hash. Each bundle holds one ServiceRequest and one Patient.
- **Cases:** `eval/cases.yaml` maps each bundle to a case with tags and an expected result. The set is 20 cases: 15 dev and 5 test.
- **Run:** `make test`: runs `data/tests/test_data.py` with the other tests.
- **Tests:** `data/tests/test_data.py` proves the case mix, the split, the frozen hash and that each bundle is valid FHIR R4B.
- **Docs:** `spec/02-compiled-spec.md` (R-M11) and `docs/test-plan.md`.
