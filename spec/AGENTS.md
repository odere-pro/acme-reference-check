---
description: "Spec folder of the referral check: the brief demands, the compiled Musts, the decided values, the regulation map and the models."
tags: [agents, spec]
timestamp: 2026-12-08T15:23:51Z
---

# spec

**Bottom line:** the requirements, decisions and regulation lists of the referral check. A person approves the intent of a requirement; no agent does.

## Why

Code, tests and docs trace to one requirement ID here (R-M1 to R-M12, R-S1 to R-S7). The regulation files tell the kit which checks apply.

## How

| File | What it holds |
|---|---|
| `01-requirements.md` | The demands and ideas of the brief, with `B-` IDs |
| `01-source-check.md` | The hash of the brief and the counts of its hidden-content markers |
| `02-compiled-spec.md` | The Musts and Extras with `R-` IDs, the eval targets, the trace check |
| `02-decisions.md` | The 17 values that the brief left open, with the decision for each |
| `03-regulations.md` | The regulations that apply, and the reason for each |
| `04-models.md` | The default model, how a run picks its model, the start checks, the local fallback and the benchmark result of each model |
| `regulations.yaml` | The regulation list that `make route` and `make regcheck` read |
| `regulation-profile.yaml` | The profile fields; each cites a line of a spec file |

- **Rules:** a decision in `02-decisions.md` wins over the brief. `02-compiled-spec.md` wins over the other files for the meaning of an `R-` ID. Do not change the ID, the priority or the meaning of a requirement without the owner.
- **Change a requirement:** edit the ID table, then run `make docs`, `make lint-tests` and `make regcheck REG=all`.
- **Line pointers:** `regulation-profile.yaml` cites line numbers. After you add or remove a line above a cited line, update the pointer so that it cites the same text.
- **Trace:** kit 0.4 removed `make verify`. `make trace` runs `scripts/trace_musts.py`: it lists each Must of `02-compiled-spec.md` with its tests, and exits 1 when a Must has no test.
- **Tests:** `data/tests/test_data.py` and the tests of each feature carry the `pytest.mark.req` mark.
- **Docs:** [TODO.md](TODO.md) lists the open items. `docs/system-design.md` and `docs/test-plan.md` build on this folder.
