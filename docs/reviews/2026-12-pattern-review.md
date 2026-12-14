---
description: "The agent review of the design patterns at b709559: the gaps between the patterns and the code, their proof and the slice plan."
tags: [record, docs]
timestamp: 2026-12-14T19:11:28Z
---

# Agent pattern review of December 2026

**Bottom line:** this is an agent review, not the review of a person. It compares the 14 patterns of `docs/patterns.md` and their decision records with the code at `b709559`. It found 1 High, 4 Medium and 4 Low gaps. The High gap is an audit field error that is not a `CodedError`: the CLI stops with a traceback and writes no audit line. Fix it first, with slice 1.

| Field | Value |
|---|---|
| Reviewer | Claude Code, an agent. No person reviewed this report |
| Date | 2026-12-14 |
| Scope | The patterns in `docs/patterns.md`, `docs/system-design.md`, `docs/adr/`, `src/AGENTS.md` and the folder `AGENTS.md` files, against `src/` |
| Code | `origin/main` at `b709559` |
| Method | The reviewer read each claim, then read the code of the claim. Each gap has a file and a line, or a script that the reviewer ran with `PYTHONPATH=src uv run python` |
| Kept | Only gaps with a proof. The 16 findings of the code review in PR 39 are not in this report |

## Gaps

The requirement IDs come from `spec/02-compiled-spec.md`. The ADR numbers refer to `docs/adr/`.

| # | Severity | File and line | Gap | Evidence | ID |
|---|---|---|---|---|---|
| 1 | High | `src/audit/line.py:30`, `src/pipeline/service.py:65`, `src/pipeline/service.py:83` | `AuditFieldError` extends `ValueError`, not `CodedError`. ADR 0010 says that each error class extends `CodedError`. The service builds the audit line outside its `try`, so the error leaves `run`. `EXIT_CODES` maps `audit_bad_field` to 1, but no code gets to the table | `main(["check", BUNDLE, "--user", "dr smith"])` raised `AuditFieldError`. It is not a `CodedError`, and the run wrote no audit file. A space in the user ID is enough | R-M10 |
| 2 | Medium | `src/pipeline/wiring.py:44-45`, `src/pipeline/wiring.py:90`, `src/pipeline/wiring.py:115`, `src/kernel/ports.py:7`, `src/resilience/ports.py:6` | Two `Clock` protocols for one time base. `Deps` carries `clock` and `timer`. `_attempt` subtracts a `clock` time from a `timer` time. When the 2 objects differ, the chain can pass the limit of 10 s. ADR 0014 says that a retry never passes the limit | A remote model that is always down, with the fallback chain and a retry policy of 10 tries and 1 s waits. One `FixedClock` for both: 9.0 s of waits. Two `FixedClock` objects: 14.0 s of waits for a limit of 10.0 s. `src/api/tests/test_api.py:84` gives `SYSTEM_CLOCK` and a `FixedClock`, so the API tests use 2 time bases | R-M9 |
| 3 | Medium | `src/gateway/door.py:94`, `src/gateway/clients.py:32`, `src/gateway/clients.py:40`, `src/config/schema.py:138` | The host check uses the host that the client states, not the URL that it calls. `AgentClient.host` comes from `route.base_url`, but `OpenRouterProvider` ignores `base_url`. Thus the allowlist check holds for each real client, and it cannot see the real host | An `openrouter` route with `base_url` set to `https://allowed.example/api/v1` gave `client.host = allowed.example`. The client called `https://openrouter.ai/api/v1/` | R-M5 |
| 4 | Medium | `src/rules/checklist.py:6`, `src/rules/record.py:7`, `src/config/__init__.py:1`, `pyproject.toml:126-129`, `pyproject.toml:166-170` | The core package `rules` imports `config.schema`. Python then runs `config/__init__.py`, which imports `config.loader` and the operations layer. The import contracts of ADR 0003 and ADR 0013 pass, because the linter sees only `config.schema`. `config/files.py:8` imports `rules`, so `config` and `rules` import each other | After `import rules`, `sys.modules` held `config.loader`, `resilience`, `resilience.retry` and `yaml`. After `import extract`, it held none of them | R-M2 |
| 5 | Medium | `src/extract/step.py:42-56`, `src/gateway/door.py:20`, `src/pipeline/tests/test_architecture.py:91` | Two model ports are outside a `ports.py`: `ModelDoor` and `ModelReply` in `extract/step.py`, and `ModelClient` in `gateway/door.py`. The port gate pins the list to `audit`, `kernel` and `resilience`, so it does not see them. No contract test runs `AgentClient` and a fake with the same assertions. ADR 0008 says that the tests of a feature use the same fake | The tests define 6 fake model clients with a `complete` method: `src/api/tests/test_api.py:45`, `src/cli/tests/test_cli.py:61`, `src/extract/tests/test_extract.py:49`, `src/gateway/tests/test_gateway.py:33`, `src/pipeline/tests/test_pipeline.py:20`, `eval/tests/test_evaltask.py:57`. `src/gateway/TODO.md` records `ModelClient` only. No `TODO.md` records `ModelDoor` | R-M9 |
| 6 | Low | `src/resilience/tests/test_clock_contract.py:1-25`, `src/kernel/fakes.py:21`, `src/resilience/fakes.py:11` | The contract test of `resilience.Clock` runs on `FakeClock` only. ADR 0008 says that the contract test runs on the real adapter and on the fake. The real adapter `SystemClock` and the fake that each pipeline test uses, `FixedClock`, never run it. The 3 adapters do not agree | `sleep(-1)` gave 3 different errors: `sleep length must be non-negative`, `negative_step` and `negative_sleep`. `FixedClock` does not record its waits. `FakeClock` has no `now` | R-M9 |
| 7 | Low | `src/config/schema.py:23`, `src/config/schema.py:56`, `src/config/schema.py:129-133` | `ModelsConfig` is a frozen dataclass, but it holds plain `dict` values. `Route.provider` and `ModelEntry.settings` are `dict` values in frozen models. `docs/patterns.md` and ADR 0011 state immutable policy objects. The API keeps one `Deps` for the life of the process (`src/api/app.py:130`) | After `load_models()`, the script removed a model from `models`, set `provider["zdr"]` to `False` and changed `settings`. Each change stayed, with no error | R-M5 |
| 8 | Low | `src/pipeline/trail.py:13-22`, `src/audit/line.py:67-84`, `src/kernel/codes.py:54-64`, `src/gateway/door.py:29-30` | Three lists name the model faults: `MODEL_FAULTS`, `AUDIT_RESULTS` and `FAULT_CODES` of `trail.py`. No test ties them. `gateway_error` is in `MODEL_FAULTS` but not in the other 2 lists, and no code raises it. A failure with this code would go into the audit line as `error` | `MODEL_FAULTS - FAULT_CODES` gave `{gateway_error}`. `gateway_error in AUDIT_RESULTS` gave `False`. Only the class `GatewayError` sets this code, and no code raises `GatewayError` itself | R-M10 |
| 9 | Low | `src/gateway/door.py:83-101`, `src/observe/step.py:21` | The gateway order is not the order in `docs/patterns.md`. The factory makes the client before the host check. A factory fault writes its own `model_call` event outside `model_step`. A PII refusal and a host refusal write no `model_call` event, so the metric does not count them. `model_step` reads `time.monotonic` and not the clock port | `door.py:84` and `door.py:95` raise before `model_step` at `door.py:96`. `door.py:92` calls `event("model_call", ...)` by hand. `Gateway.__init__` takes no clock | R-M5 |

### Not repeated from the code review

- The code review of PR 39 records the `RuntimeError(Code...)` values in `src/gateway/clients.py:28` and `src/gateway/clients.py:56` (its findings 6 and 7). These errors also break the rule of ADR 0010, but this report does not count them again.
- The code review records the thread of `call_with_limit` (its findings 2 and 9) and the breaker state (its findings 10 and 11).

### Claims that the code keeps

- **One model door.** No code outside `src/gateway/` imports a provider library. The PII check runs first in `Gateway.call`.
- **Error codes and fault groups.** Each member of `Code` except `ok` is in exactly one fault group. `EXIT_CODES` and `HTTP_STATUS` map each group. Each string in the `codes.py` of an operations module is a member of `Code` (`src/pipeline/tests/test_operations.py:17-31`).
- **Closed audit schema.** `AuditEvent` and `AuditLine` have the same 14 fields in the same order. `extra="forbid"` stops a field that only one of them has.
- **Feature layering.** The real imports of each package match the import column of the map in `src/AGENTS.md`. Gap 4 is about the side effect of a package import, not about the table.
- **Audit sink.** `FileAuditSink` and `MemoryAuditSink` run the same contract test (`src/audit/tests/test_sink_contract.py`).
- **Configuration as data.** The retry and breaker values come from the closed `resilience:` part of `models.yaml`, through `from_mapping`.

## Slice plan

Each slice is one branch and one PR, with 300 production lines or less and one requirement ID. Write the first test, see it fail, then change the code. The slices are in the order of the fixes. `python -m devkit_lints.slice_check --plan` checked this plan.

<!-- slice-plan: start -->
Budget from devkit.toml [slice]: 300 lines, 1 requirement ID for each slice.

## Slice 1: make the audit field error a coded error

- Goal: gap 1. `AuditFieldError` extends `CodedError`. The service builds each audit line inside its `try` and gives `audit_bad_field` as a code fault (R-M10).
- Files: `src/audit/line.py`, `src/pipeline/service.py`, `src/cli/tests/test_cli.py`, `src/audit/tests/test_audit.py`
- First test: `main(["check", BUNDLE, "--user", "dr smith"])` returns exit code 1, prints `audit_bad_field` to stderr and raises nothing.
- Line estimate: 30
- Explain: the owner decides if a failed audit field gives a failure line with a safe user value or no line. ADR 0010 then gets one sentence.

## Slice 2: one clock port for one time base

- Goal: gaps 2 and 6. One `Clock` protocol in `kernel/ports.py` with `monotonic`, `now` and `sleep`. `Deps` carries one clock. One contract test runs on `SystemClock` and on `FixedClock` (R-M9).
- Files: `src/kernel/ports.py`, `src/kernel/fakes.py`, `src/pipeline/wiring.py`, `src/cli/main.py`, `src/api/app.py`, `src/kernel/tests/test_clock_contract.py`, `src/pipeline/tests/test_retry.py`
- First test: an outcome test runs a remote model that is always down, with the fallback chain. The policy has 10 tries with 1 s waits. The total wait is 10 s or less.
- Line estimate: 90
- Explain: `resilience` must not import `kernel` (ADR 0013). Keep `resilience.ports.Clock` as a structural subset, and add an architecture test that `kernel.Clock` satisfies it. Remove `FakeClock`, or make it a subclass of `FixedClock` that records the waits.

## Slice 3: check the host that the client calls

- Goal: gap 3. The client states the host of the URL that it calls. The gateway checks the host of the route in `models.yaml`, and the factory refuses a client whose real base URL has a different host (R-M5).
- Files: `src/gateway/clients.py`, `src/gateway/door.py`, `src/gateway/tests/test_gateway.py`
- First test: an `openrouter` route with `base_url` `https://allowed.example/api/v1` gives `host_refused`, and the fake transport gets no request.
- Line estimate: 40
- Explain: give `OpenRouterProvider` the `base_url` of the route, or read the host from the base URL of the provider.

## Slice 4: move the checklist schema out of the config package

- Goal: gap 4. The core package `rules` loads no part of the boundary or the operations layer at import (R-M2).
- Files: `src/rules/schema.py`, `src/rules/checklist.py`, `src/rules/record.py`, `src/config/schema.py`, `src/config/loader.py`, `src/pipeline/tests/test_architecture.py`
- First test: a subprocess runs `import rules` and checks that `sys.modules` holds no `config.loader`, no `resilience` and no `yaml`.
- Line estimate: 60
- Explain: move `Checklist` and `ChecklistElement` to `rules`. `config.loader` imports them from `rules`. Add a forbidden contract from `rules` to `config`.

## Slice 5: put the model ports in ports files with one fake

- Goal: gap 5. `ModelClient` goes to `gateway/ports.py` and `ModelDoor` goes to `extract/ports.py`. Each has one fake and one contract test. The tests use these fakes (R-M9).
- Files: `src/gateway/ports.py`, `src/gateway/fakes.py`, `src/gateway/tests/test_client_contract.py`, `src/extract/ports.py`, `src/extract/fakes.py`, `src/pipeline/tests/test_architecture.py`, `devkit.toml`
- First test: the port gate finds `extract` and `gateway`, and it fails on a `Protocol` in a file that is not `ports.py`.
- Line estimate: 120
- Explain: the contract test runs `AgentClient` with a fake HTTP transport and the fake client. Both give the same error type for a down host. Move the regcheck anchor `gateway_client` in the same change. Move the 6 test fakes in a later test-only change.

## Slice 6: make the model configuration read-only

- Goal: gap 7. `ModelsConfig`, `Route.provider` and `ModelEntry.settings` are read-only after `load_models` (R-M5).
- Files: `src/config/schema.py`, `src/config/loader.py`, `src/config/tests/test_config.py`
- First test: after `load_models()`, a change to `models`, to `routes`, to `provider` or to `settings` raises `TypeError`.
- Line estimate: 30
- Explain: wrap each mapping in `MappingProxyType`. The client makes its own copy of `settings`.

## Slice 7: derive the audit results from the fault groups

- Goal: gap 8. `FAULT_CODES` of `trail.py` and `AUDIT_RESULTS` come from `MODEL_FAULTS` and `START_FAULTS`. Remove `gateway_error`, or give it a raise site (R-M10).
- Files: `src/kernel/codes.py`, `src/pipeline/trail.py`, `src/audit/line.py`, `src/gateway/door.py`, `src/kernel/tests/test_codes.py`
- First test: each code of `MODEL_FAULTS` that a check can end with is in `AUDIT_RESULTS`, and `trail._result` keeps it.
- Line estimate: 30
- Explain: the owner decides if `gateway_error` stays. A code with no raise site is a dead row in each table.

## Slice 8: one model step for each gateway exit

- Goal: gap 9. Each exit of `Gateway.call` writes one `model_call` event through `model_step`, refusals too. The gateway takes the clock port (R-M5).
- Files: `src/gateway/door.py`, `src/observe/step.py`, `src/gateway/tests/test_gateway.py`, `docs/patterns.md`
- First test: a PII refusal and a host refusal each write one `model_call` event with outcome `pii_refused` and `host_refused`.
- Line estimate: 40
- Explain: update the order in `docs/patterns.md` to the order of the code, or move the host check before the factory.
<!-- slice-plan: end -->
