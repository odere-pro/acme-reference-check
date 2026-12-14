---
description: "Map of the source folders: one folder per feature, the call order of one check and the import rules."
tags: [agents, src]
timestamp: 2026-12-08T15:23:51Z
---

# src

**Bottom line:** `src/` holds one top-level Python package per feature. Only `pipeline` wires the features together. Only an entry point imports `pipeline`.

## Why

A small folder per feature keeps each change local and each rule easy to find. It serves R-M1 to R-M12.

## How

| Feature | What it does | Imports |
|---|---|---|
| `kernel` | The clock port, the codes, the fault groups and the end states | none |
| `privacy` | Masks identity text, finds personal data | none |
| `config` | The settings, `models.yaml`, the checklist and the prompt with closed schemas, the model choice and the fallback chain | `extract`, `kernel`, `rules` |
| `audit` | The audit line, the `AuditSink` port and its file adapter | `kernel` |
| `observe` | The app log and the traces, with codes only | `audit`, `kernel` |
| `bundle` | Reads a FHIR bundle into a `Referral` | `kernel`, `privacy` |
| `rules` | Checklist rules and the record check | `bundle`, `config` |
| `secure` | The checks of the local route, the host allowlist and the body limits | none |
| `gateway` | The one door to a model | `config`, `kernel`, `observe`, `privacy`, `resilience`, `secure` |
| `extract` | The model step: finds text and quotes | `gateway`, `kernel`, `privacy` |
| `validate` | Checks each quote against the text | `extract` |
| `merge` | One finding per element | `extract`, `rules` |
| `pipeline` | Wires one check, checks the selected model before the start, runs the fallback chain, defines the output and runs the one flow of a check in `service.py` | all features above |
| `api` | Local HTTP API with Swagger, for tests | `pipeline.service`, `audit`, `bundle`, `config`, `gateway`, `kernel`, `observe`, `rules` |
| `cli` | Command `refgap check` and its exit codes | `pipeline.service`, `audit`, `bundle`, `config`, `gateway`, `kernel`, `observe`, `rules` |

- **Call order of one check:** `bundle` reads the referral, `rules` gives the facts and `privacy` masks the text. Then `extract` calls the model through `gateway`, `validate` checks the quotes and `merge` makes one finding per element. Last, `pipeline.service.run` writes the audit line before the entry point gives the output.
- **Import rules:** use absolute imports only. `pipeline` is the one composition root. Only an entry point (`cli` or `api`) imports `pipeline`, and only `pipeline.service`. No feature imports an entry point.
- **Core and boundary:** architecture decision record (ADR) [0003](../docs/adr/0003-feature-packages.md) puts each feature in the core or at the boundary. The core takes values and gives values. `make lint-layers` stops an import from the core to the boundary.
- **Operations layer:** `observe`, `secure` and `resilience` will hold all operational logic ([ADR 0013](../docs/adr/0013-operations-layer.md), Accepted). They import no package of this app. The core does not import them. Only `gateway`, `pipeline`, `cli` and `api` attach them.
  - `observe` gives the log events, the traces and the metrics ([ADR 0016](../docs/adr/0016-metrics.md)).
  - `secure` gives the host check, the local-route check, the body limits, basic authentication and TLS ([ADR 0015](../docs/adr/0015-api-access.md)).
  - `resilience` gives the time limit, the retry with backoff, the fallback loop and the circuit breaker ([ADR 0014](../docs/adr/0014-resilience-policy.md)).
- **Ports:** a port is a narrow `Protocol` in `<feature>/ports.py`, with a fake in `<feature>/fakes.py` and one contract test ([ADR 0008](../docs/adr/0008-ports-and-fakes.md)). Before a change to the structure, read the Enforcement part of ADRs 0003 and 0007 to 0012.
- **Run:** `make test`: runs the tests of all features.
- **Tests:** `src/pipeline/tests/test_packages.py` proves that each feature is a top-level package.

### Add a feature

1. Make the folder `src/<feature>/`.
2. Add `__init__.py` with `__all__`.
3. Add `tests/test_*.py` with a `pytest.mark.req` mark.
4. Add `AGENTS.md` with a Bottom line, a Why part and a How part.
5. Add `"src/<feature>"` to the `packages` list in `pyproject.toml`.
6. Add a row to the map in this file.
