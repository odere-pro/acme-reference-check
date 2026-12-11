---
description: "The design patterns of the referral check: where each one is in the code, its decision record, its gate and how to extend it."
tags: [design, architecture, agents]
timestamp: 2026-12-14T19:00:00Z
---

# Patterns

**Bottom line:** the referral check uses 14 named patterns. The table gives the code, the decision record and the gate of each pattern. Before you add or change a pattern, read its row and its part below. Then extend the pattern in the same place, and keep its gate green.

| Field | Value |
|---|---|
| Input | `docs/system-design.md`, `src/AGENTS.md`, the architecture decision records (ADR) in `docs/adr/` |
| Gate | `scripts/tests/test_patterns_doc.py::test_each_code_reference_of_the_patterns_doc_exists` |
| Diagrams | `scripts/diagrams.py` writes each diagram. Run `make diagrams` after a change to the script |

## Pattern map

Each code cell has the form `path::name`. The gate in `make test` fails when a path or a name does not exist. Thus a rename in the code must also change this file.

| Pattern | Why | Code | Decision | Gate |
|---|---|---|---|---|
| Composition root | One flow runs each check, so the CLI and the API give the same result and the same audit line | `src/pipeline/wiring.py::Deps`, `src/pipeline/service.py::run` | [ADR 0009](adr/0009-one-use-case-service.md) | The import contracts of ADR 0003 and ADR 0009 in `pyproject.toml` |
| Ports and fakes | A test gives a fake for each file, clock, model and audit log, so each test is fixed and uses no network | `src/kernel/ports.py::Clock`, `src/kernel/fakes.py::FixedClock`, `src/extract/ports.py::ModelDoor`, `src/gateway/ports.py::ModelClient`, `src/audit/ports.py::AuditSink`, `src/api/ports.py::FeedbackSink` | [ADR 0008](adr/0008-ports-and-fakes.md) | `src/pipeline/tests/test_architecture.py::test_each_port_has_a_fake_a_contract_test_and_a_narrow_interface` |
| One model door | Each model call passes one gate: the check for personal data, the host allowlist, the time limit and the metrics | `src/gateway/door.py::Gateway.call` | [ADR 0001](adr/0001-rules-decide-model-extracts.md) | `src/gateway/tests/test_one_door.py::test_no_model_door_outside_the_gateway` |
| Masked text type | The type check stops text that is not masked before it gets to the model. The gateway check stays as the second guard | `src/privacy/mask.py::MaskedText`, `src/privacy/mask.py::mask` | [ADR 0012](adr/0012-masked-text-type.md) | `src/pipeline/tests/test_architecture.py::test_only_privacy_makes_masked_text_and_the_model_gets_only_masked_text` |
| Error codes and fault groups | Each fault has one code, so the exit code, the HTTP status and the audit line agree | `src/kernel/codes.py::Code`, `src/kernel/codes.py::FAULT_GROUPS`, `src/cli/exits.py::EXIT_CODES`, `src/api/status.py::HTTP_STATUS` | [ADR 0010](adr/0010-error-codes-and-end-states.md) | `src/kernel/tests/test_codes.py::test_each_code_is_in_exactly_one_fault_group_or_is_ok` |
| Configuration at the boundary | Only the entry points read the environment and the files, so the core gets values and stays easy to test | `src/config/settings.py::Settings.from_env`, `src/resilience/config.py::RetryPolicy.from_mapping` | [ADR 0011](adr/0011-configuration.md) | `src/pipeline/tests/test_architecture.py::test_only_the_entry_points_read_the_environment` |
| Operations layer | A sidecar in the process: the retry, the guards and the metrics stay out of the core, and a project can copy one module. A sidecar process adds a process, a network call and a deployment | `src/observe/`, `src/secure/`, `src/resilience/` | [ADR 0013](adr/0013-operations-layer.md) | The 3 import contracts of ADR 0013 in `pyproject.toml`, and `src/pipeline/tests/test_architecture.py::test_the_operation_modules_read_no_environment_and_no_file` |
| Time limit | The GP never waits more than 10 s. After the limit the check gives the rules-only result | `src/resilience/limit.py::call_with_limit` | [ADR 0002](adr/0002-model-time-limit-10s.md) | `src/resilience/tests/test_limit.py::test_outcome_a_slow_call_gives_time_out` |
| Retry with backoff | A short fault of the model gets a new try, and each wait stays inside the 10 s limit | `src/resilience/retry.py::retry`, `src/resilience/config.py::backoff`, `src/pipeline/wiring.py::RETRY_TABLE` | [ADR 0014](adr/0014-resilience-policy.md) | `src/pipeline/tests/test_retry.py::test_outcome_a_model_that_stays_down_gives_a_degraded_result_inside_the_limit` |
| Circuit breaker | After repeated faults a check skips the model at once and does not wait for the limit | `src/resilience/breaker.py::Breakers`, `src/pipeline/wiring.py::BREAKER_FAULTS` | [ADR 0014](adr/0014-resilience-policy.md) | `src/pipeline/tests/test_breaker.py::test_outcome_after_n_faults_the_next_check_skips_the_model_with_circuit_open` |
| Fallback chain | When the OpenRouter model fails, the local model answers, so the check keeps its model step | `src/resilience/retry.py::first_good`, `src/pipeline/wiring.py::_extract`, `src/config/loader.py::attempts` | [ADR 0007](adr/0007-model-choice-and-local-fallback.md) | `src/pipeline/tests/test_architecture.py::test_one_loop_runs_the_chain_and_the_chain_comes_from_config` |
| Guard checks | A wrong host, a wrong route or a large body stops before the check starts | `src/secure/checks.py::allowed_host`, `src/secure/checks.py::has_local_route`, `src/secure/checks.py::size_ok` | [ADR 0004](adr/0004-local-http-api.md) | `src/secure/tests/test_checks.py::test_a_host_must_be_in_the_allowlist` |
| Authentication middleware | A wrong credential stops before a check, so the API writes no audit line for it | `src/secure/token.py::BearerMiddleware`, `src/secure/auth.py::BasicAuthMiddleware`, `src/api/app.py::create_app` | [ADR 0024](adr/0024-oidc-access-tokens.md) | `src/api/tests/test_auth.py::test_outcome_no_header_gives_401_and_no_audit_line` |
| Metrics from events | One event feeds the log and the metric, so they cannot disagree, and each metric label is a token | `src/observe/log.py::event`, `src/observe/metrics.py::MetricRow`, `src/pipeline/meters.py::METRICS_TABLE`, `src/observe/step.py::model_step` | [ADR 0016](adr/0016-metrics.md) | `src/pipeline/tests/test_metrics_table.py::test_each_event_in_the_code_has_one_row_and_each_row_has_an_event` |

## Patterns on the diagrams

![Module layout: the entry points, the composition root, the boundary, the core and the operations layer](diagrams/module-layout.svg)

![Model call: the patterns on the path of one check](diagrams/model-call.svg)

- Each lane of the model call gives a pattern and its file. The middleware, the retry, the breaker and the time limit wrap the gateway. The core does not see them.

Each row gives one pattern, the diagram that shows it, the label to find on that diagram and how the check uses the pattern there. The gate `scripts/tests/test_patterns_doc.py` fails when a pattern of the map has no row, or when the label is not on the diagram.

| Pattern | Diagram | Label | How the check uses it |
|---|---|---|---|
| Composition root | `module-layout` | "Composition root" | `pipeline` joins the features. `cli` and `api` call only `service.run` |
| Ports and fakes | `module-layout` | "Boundary" | The boundary band holds the adapters. A core feature asks for a port. The composition root gives the adapter, and a test gives the fake |
| One model door | `model-call` | "One model door" | Each model call goes through `Gateway.call` |
| Masked text type | `data-flow` | "masked text only" | The mask sends only masked text to the AI Gateway |
| Error codes and fault groups | `model-call` | "Classify the fault code" | Each fault comes back as a code. The retry table and the breaker table read the code |
| Configuration at the boundary | `module-layout` | "settings and policies" | The entry points read the environment and `models.yaml` once. The core gets the values |
| Operations layer | `module-layout` | "Operations layer (ADR 0013)" | `observe`, `secure` and `resilience` import no package of the app |
| Time limit | `retry-timeline` | "10 s limit, ADR 0002" | Each try and each wait stays inside the 10 s limit |
| Retry with backoff | `retry-timeline` | "wait 0.5 s" | A retry waits longer after each fault |
| Circuit breaker | `circuit-breaker` | "Half-open" | 3 faults open the breaker. After 30 s, 1 trial call closes it or opens it again |
| Fallback chain | `ai-unavailable` | "fallback call" | After a fault of the OpenRouter model, the local model answers |
| Guard checks | `model-call` | "2 guard: allowed_host" | The gateway refuses a host that is not in the allowlist |
| Authentication middleware | `model-call` | "Auth middleware" | `BasicAuth.check` refuses a wrong header with 401 and writes no audit line |
| Metrics from events | `model-call` | "3 metrics: model_step" | Each model call gives one event, and the metrics come from the events |

## Use and extend each pattern

### Composition root

- **Use:** `pipeline` joins the features. `cli` and `api` call only `pipeline.service.run`.
- **Extend:**
  1. Add a new value to `Deps` in `src/pipeline/wiring.py`.
  2. Give the value in `cli.main` and in `api.create_app`.
  3. Do not import `pipeline` from a feature.

### Ports and fakes

- **Use:** a core feature asks for a narrow `Protocol`, not for an adapter. A test gives the fake.
- **Extend:**
  1. Add `<feature>/ports.py` with 1 or 2 methods.
  2. Add `<feature>/fakes.py` and one contract test that runs on the fake and on the real adapter.
  3. Give the real adapter in `pipeline` or in an entry point.

### One model door

- **Use:** each model call goes through `Gateway.call`. The gateway runs `observe.model_step` around each step. Inside it, the steps are in this order: the PII check, the client, the host check and `resilience.call_with_limit`. The host check compares the host with the route and runs `secure.allowed_host`. Thus each exit writes one `model_call` event.
- **Extend:** add a new model or route in `models.yaml`, not in code. Do not import a provider library outside `src/gateway/`.

### Masked text type

- **Use:** only `privacy.mask` makes a `MaskedText`. The gateway accepts only a `MaskedText`.
- **Extend:** add a new kind of personal data to `PATTERNS` in `src/privacy/mask.py`. Put each test value with the shape of personal data in `src/privacy/tests/fixtures/`.

### Error codes and fault groups

- **Use:** code raises a `CodedError` with a member of `Code`. Each entry point maps the group of the code to an exit code or an HTTP status.
- **Extend:**
  1. Add the member to `Code` in `src/kernel/codes.py`.
  2. Put it in one fault group.
  3. If an operations module raises it, add the string to the `codes.py` of that module.

### Configuration at the boundary

- **Use:** only `Settings.from_env` reads the environment. Each policy object is a frozen dataclass with `from_mapping`.
- **Extend:**
  1. Add the variable to `Settings`.
  2. Add the value to the closed schema in `src/config/schema.py`.
  3. Build the policy in `src/config/loader.py`, for example `retry_policy`.

### Operations layer

- **Use:** the 3 modules import only the standard library and their own third-party library. The app glue is in `config` and `pipeline`.
- **Extend:**
  1. Put a new operational function in the module that owns its concern.
  2. Give each rule of this app as a function argument, for example `classify` of `retry`.
  3. Add its code string to the `codes.py` of the module.
  4. Update the part "Reuse in another project" of the module `AGENTS.md`.

### Time limit

- **Use:** `call_with_limit(fn, wait_s, errors)` runs one call in a thread. It raises `TimedOut` or `CallFailed`.
- **Extend:** do not start a thread outside `resilience`. The gate `test_only_resilience_imports_threading` stops it.

### Retry with backoff

![Retry with backoff inside the 10 s limit](diagrams/retry-timeline.svg)

- **Use:** `retry(fn, policy, clock, classify, deadline, on_retry)`. `classify` gives `Wait.STOP`, `Wait.AT_ONCE` or `Wait.BACKOFF`. A retry starts only when `min_try_s` is left after its wait.
- **Extend:**
  1. Add a row for a new code to `RETRY_TABLE` in `src/pipeline/wiring.py`. A code with no row stops.
  2. Change the values in the `resilience.retry` part of `models.yaml`, not in code.
  3. Add an outcome test with `FixedClock` in `src/pipeline/tests/test_retry.py`.

### Circuit breaker

![Circuit breaker: the 3 states of one model](diagrams/circuit-breaker.svg)

- **Use:** `Breakers.call(key, fn, counts)` keeps one breaker for each model. The API keeps one `Breakers` in `Deps`. A CLI run makes a new set.
- **Extend:**
  1. Add a code to `BREAKER_FAULTS` only when the code shows a model that is down.
  2. Change `faults` and `cool_s` in the `resilience.breaker` part of `models.yaml`.
  3. Add a state test with `FakeClock` in `src/resilience/tests/test_breaker.py`.

### Fallback chain

![AI unavailable: the check gives the rules-only result](diagrams/ai-unavailable.svg)

- **Use:** `attempts` gives the models and the time of each. `first_good(steps, stop, on_next)` runs them in order. A refusal stops the chain.
- **Extend:** change the chain in `models.yaml` and in `attempts`. Do not add a second loop. The chain gate fails on more than 2 `except ExtractFailed` handlers in `src/pipeline/wiring.py`.

### Guard checks

- **Use:** each check of `secure` returns `True` or `False`. The caller raises its own coded error.
- **Extend:** add a pure check to `src/secure/checks.py` with a policy from `src/secure/config.py`. Raise the error in the caller, for example in `src/api/guard.py`.

### Authentication middleware

- **Use:** `BasicAuthMiddleware` wraps the web app in `create_app`. Each path except `/health` and `/ready` needs the credential.
- **Extend:** a sign-on can replace `BasicAuth` behind the same middleware. Keep the 401 body and the `unauthorized` event. Never put a credential in a log line.

### Metrics from events

- **Use:** a call of `event(name, **fields)` writes the log line and feeds the meter. `model_step` writes the `model_call` event.
- **Extend:**
  1. Add a row for a new event name to `METRICS_TABLE` in `src/pipeline/meters.py`.
  2. Use only labels from the closed list of token labels.
  3. Do not call the meter directly.
