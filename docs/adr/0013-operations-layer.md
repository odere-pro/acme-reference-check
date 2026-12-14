---
description: "The decision on the operations layer: 3 self-contained modules, observe, secure and resilience, that hold all operational logic and import no app package."
tags: [adr, docs]
timestamp: 2026-12-14T09:59:05Z
---

# ADR 0013: an operations layer of 3 self-contained modules

**Bottom line:** all operational logic will go into 3 modules: `observe`, `secure` and `resilience`. These modules will import no package of this app. The core will not import them. Only `gateway`, `pipeline`, `cli` and `api` will attach them.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14 |
| Requirement | R-M9, R-M10 |
| Source | `src/gateway/door.py`, `src/extract/step.py`, `src/pipeline/wiring.py`, `src/api/guard.py`, `src/api/intake.py`, `src/observe/` |

## Context

The operational logic is in the same modules as the logic of the check:

- `gateway/door.py` holds the guard for personally identifiable information (PII), the host allowlist, the time-limit thread, the span and the log event.
- `extract/step.py` holds the retry loop on a bad schema. `pipeline/wiring.py` holds the fallback loop.
- `api/guard.py` and `api/intake.py` hold the route guard and the body limits.
- `observe` imports `audit` and `kernel`. Thus a different project cannot use `observe` without these packages.

The owner wants a sidecar pattern inside the one application. A different project must be able to reuse one module folder with a new configuration.

## Options

1. **Keep the current layout.** Each feature keeps its operational code. A new capability, such as a circuit breaker, goes into the feature that needs it.
2. **A separate sidecar process now.** A proxy process holds the retry, the access control and the metrics. This adds a process, a network call and a deployment.
3. **An in-process operations layer of 3 self-contained modules.** The core calls a port. The boundary attaches the layer. A later move to a sidecar process replaces a wrapper and changes no core code.

## Decision

Option 3. The code will obey these 5 rules:

1. `observe`, `secure` and `resilience` will import only the standard library and their own third-party library. `observe` can import `opentelemetry`. They will import no feature of this app, also not `kernel`.
2. Each module will own its parts, so that the module works alone in a different project:
   - `config.py` holds frozen dataclasses with a `from_mapping(mapping)` constructor and its validation. No module reads the environment or a file.
   - `codes.py` holds the code strings of the module. A test of this app proves that each code is a member of `kernel.Code`.
   - `ports.py` and `fakes.py` hold the narrow `Protocol` types of the module, for example its own `Clock` with `monotonic` and `sleep`. The types are structural, so `kernel.SystemClock` and `FixedClock` satisfy them.
3. The core (`privacy`, `rules`, `validate`, `merge`, `extract`, `bundle.model` and `kernel`) will not import the operations layer.
4. Only `gateway`, `pipeline`, `cli` and `api` will attach the layer. The glue of this app is in `config` and `pipeline`. The glue tells which code is transient and which configuration part gives a policy.
5. The domain rules will stay in the core. These rules are `privacy.mask`, the quote check and the schema of the audit line. Architecture decision record (ADR) [0012](0012-masked-text-type.md) gives `privacy.mask`.

The gateway stays the one model door (hard rule 2). `Gateway.call` will become a short sequence: the PII check, `secure.allowed_host`, `observe.model_step` and `resilience.call_with_limit`. The gateway calls `privacy.find_pii` itself, because `secure` cannot import `privacy`.

## Consequences

- The core calls a port and knows no operational detail.
- A different project can reuse `src/resilience`, `src/secure` or `src/observe` and give it a mapping.
- Each module repeats a small part of `kernel`, such as its codes and its `Clock` protocol. One test of this app keeps the codes the same as `kernel.Code`.
- The regcheck anchors and the names H1 to H6 do not change.

## Enforcement

| Rule | Gate | Fails when |
|---|---|---|
| The 3 modules import no app package | An import-linter contract in `make lint-layers` | `observe`, `secure` or `resilience` imports a package of this app |
| The 3 modules are independent | An import-linter independence contract in `make lint-layers` | One of the 3 modules imports a different one of the 3 |
| The core does not import the layer | An import-linter contract in `make lint-layers` | A core module imports `observe`, `secure` or `resilience` |
| No module reads the environment or a file | `test_architecture.py` in `make test` | One of the 3 modules uses `os.environ`, `open` or `Path.read_*` |
| Each module owns its parts | `test_architecture.py` in `make test` | One of the 3 modules has no `config.py` or no `codes.py` |
| The module codes are app codes | A test in `make test` | A code in a `codes.py` is not a member of `kernel.Code` |

Card B1 added the import contract for `observe`. Card B3 added both contracts in full and the `test_architecture.py` gates, and set this ADR to Accepted. Card B4 moved the span, the timer and the event to `observe.model_step`. `extract.step` now uses the port `ModelDoor` and does not import `gateway`. Thus the core contract also forbids the indirect imports.

**Reviewer checks:** the reviewer checks that the glue of this app stays in `config` and `pipeline`, and not in the 3 modules.
