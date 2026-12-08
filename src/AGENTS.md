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
| `config` | The settings, `models.yaml`, the checklist and the prompt with closed schemas, the model choice, the fallback chain and the policies of `resilience` | `extract`, `kernel`, `resilience`, `rules` |
| `audit` | The audit line, the `AuditSink` port and its 2 file adapters | `kernel` |
| `observe` | Operations layer: the app log, the traces, the metrics and `model_step`, with codes only | none |
| `bundle` | Reads a FHIR bundle into a `Referral` | `kernel`, `privacy` |
| `rules` | The checklist schema, the checklist rules and the record check | `bundle` |
| `secure` | Operations layer: the checks of the local route, the host allowlist and the body limits, basic authentication and the TLS pair | none |
| `resilience` | Operations layer: the time limit, the retry with backoff, the minimum try time, the circuit breaker and the fallback helper | none |
| `gateway` | The one door to a model | `config`, `kernel`, `observe`, `privacy`, `resilience`, `secure` |
| `extract` | The model step: finds text and quotes through the port `ModelDoor` | `kernel`, `privacy` |
| `validate` | Checks each quote against the text | `extract` |
| `merge` | One finding per element | `extract`, `rules` |
| `pipeline` | Wires one check, checks the selected model before the start, runs the fallback chain, defines the output and runs the one flow of a check in `service.py` | all features above |
| `api` | Local HTTP API with Swagger, basic authentication and an optional TLS pair, for tests | `pipeline.service`, `audit`, `bundle`, `config`, `gateway`, `kernel`, `observe`, `resilience`, `rules`, `secure` |
| `cli` | Command `refgap check` and its exit codes | `pipeline.service`, `audit`, `bundle`, `config`, `gateway`, `kernel`, `observe`, `resilience`, `rules` |

- **Call order of one check:** `bundle` reads the referral, `rules` gives the facts and `privacy` masks the text. Then `extract` calls the model through `gateway`, `validate` checks the quotes and `merge` makes one finding per element. Last, `pipeline.service.run` writes the audit line before the entry point gives the output.
- **Import rules:** use absolute imports only. `pipeline` is the one composition root. Only an entry point (`cli` or `api`) imports `pipeline`, and only `pipeline.service`. No feature imports an entry point.
- **Core and boundary:** architecture decision record (ADR) [0003](../docs/adr/0003-feature-packages.md) puts each feature in the core or at the boundary. The core takes values and gives values. `make lint-layers` stops an import from the core to the boundary.
- **Operations layer:** `observe`, `secure` and `resilience` hold all operational logic ([ADR 0013](../docs/adr/0013-operations-layer.md)). They import no package of this app. The core does not import them. Only `gateway`, `config`, `pipeline`, `cli` and `api` use them.
  - `observe` gives the log events, the traces, the metrics and `model_step` ([ADR 0016](../docs/adr/0016-metrics.md)). The gateway runs `model_step`. The pipeline gives the metrics table. The 2 entry points start the log, the traces and the metrics.
  - `secure` gives the host check, the local-route check, the body limits, the access token check ([ADR 0024](../docs/adr/0024-oidc-access-tokens.md)), basic authentication and the TLS pair ([ADR 0015](../docs/adr/0015-api-access.md)). The gateway runs the host check. The API attaches the rest.
  - `resilience` gives the time limit, the retry with backoff, the minimum try time, the circuit breaker and the fallback helper ([ADR 0014](../docs/adr/0014-resilience-policy.md)). The gateway runs the time limit. The configuration package builds the policies. The pipeline runs the retry, the breakers and the chain. The API keeps one breaker set.
  - The `AGENTS.md` of each module has a part "Reuse in another project".
- **Patterns:** [docs/patterns.md](../docs/patterns.md) maps each pattern to its code, its ADR and its gate. Before you add a retry, a check, a port or a middleware, read its row. Extend the pattern that exists. Do not write a second copy.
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
