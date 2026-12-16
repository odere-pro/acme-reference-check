---
description: "The test plan: where each test lives, one outcome test for each Must, the failure paths, the golden test and the fake model."
tags: [test-plan, docs]
timestamp: 2026-12-08T15:31:39Z
---

# Test plan

**Bottom line:** each Must R-M1 to R-M10 has one outcome test. The outcome test runs the CLI on a synthetic bundle with the fake model. Thirteen failure paths have their own tests, with the fallback from an OpenRouter model to the local model. Thirteen tests use a failing or hanging model and expect `degraded: true`. R-M11 and R-M12 trace to the eval thresholds of `eval/thresholds.yaml`. Each test lives beside its code, and a golden test pins the outputs of the 20 synthetic bundles.

| Field | Value |
|---|---|
| Input | `spec/02-compiled-spec.md`, `spec/02-decisions.md`, `docs/system-design.md`; from the input pack: `eval/thresholds.yaml` |
| Test runner | `make test`: pytest, no sockets, no model keys, coverage gate 85 % |
| Model in tests | The fake model only. A real model runs only in `make eval` |

## Rules for each test

- Each test has `@pytest.mark.req("R-Mn")` with one requirement ID. `make lint-tests` checks the mark.
- Each test uses a fixed clock, a fixed seed and a synthetic bundle from `data/synthetic/` or a `fixtures` folder beside the tests.
- No test uses the network. `pytest-socket` blocks it.
- No test sleeps. The hanging model waits on an event that the test never sets, and the gateway time limit in the test is 0.05 s.
- The test data has fake personal data only. The fake values look real so that the mask can find them.

## Where the tests live

Each feature has its tests in its own `tests` folder. `uv run pytest --collect-only -q` gives the count. `make test` skips the tests with the `model` mark.

| Folder | What they prove |
|---|---|
| `src/api/tests/` | The HTTP API: the same output as the CLI, the degraded result, 13 corrupted bundles, the size and media type limits also for a chunked body, a frozen model config, no request text in a response or an audit line, one audit line per request and the start guards |
| `src/cli/tests/` | The outcome tests of R-M1 to R-M10, the failure paths, the degraded tests, the fallback to the local model and the golden test. `test_e2e_model.py` holds the tests with the real model |
| `src/bundle/tests/` | Each synthetic bundle loads into one `Referral`. A bad bundle gives `bad_bundle`, and the error holds no bundle text |
| `src/rules/tests/` | The checklist of decisions S2 and S16, and the record check: lab age and active medicines |
| `src/validate/tests/` | The quote check, also for a quote in a sentence that speaks to the checker, in English and Swedish |
| `src/extract/tests/` | The closed schema, the retries, the degraded results and the digest of the prompt body |
| `src/audit/tests/` | The audit line: the design fields, no free text, the keyed hash and the audit key |
| `src/config/tests/` | The closed schemas and the loaders of `models.yaml` and the checklist, the model choice, the eval gate of OpenRouter models and the fallback model |
| `src/merge/tests/` | One finding per element, `conflict` and `outdated` |
| `src/gateway/tests/` | The model door: refusals, the allowlist, the time limit and the call to the selected model |
| `src/privacy/tests/` | The mask of planted personal data |
| `src/observe/tests/` | The JSON log lines, the log level and the trace modes |
| `src/kernel/tests/` | The clock port, the fixed clock of the tests and the closed set of codes |
| `src/resilience/tests/` | The time limit, the retry, the circuit breaker, the thread limit and the fallback loop |
| `src/secure/tests/` | The route and host checks, the body limits, basic authentication, the throttle and the TLS pair |
| `src/pipeline/tests/` | The wiring of one check: the output contract, the service, the retry, the breaker, the model-off flag, the text limit, the thread limit and the architecture gates |
| `scripts/tests/` | The repo tools, for example the spec lint, the frontmatter check and the demo check |
| `eval/tests/` | The eval task, the scorer, the cost script, the bench and the daily probe |
| `data/tests/` | The case counts, the split, the frozen hash of the test split and valid FHIR bundles |

## Golden test

`src/cli/tests/test_cli.py::test_outcome_golden_outputs_are_unchanged` (R-M8) pins the behaviour of the check. It runs the CLI two times on each of the 20 bundles in `data/synthetic/`. One run has a fake model that answers, and one run has a fake model that is down.

| Digest in `src/cli/tests/fixtures/golden.json` | What it pins |
|---|---|
| `out_ok` | The 20 outputs with the model that answers |
| `sent` | The 20 texts that the model gets |
| `out_down` | The 20 degraded outputs |
| `prompt_body` | The prompt file `src/extract/prompts/extract@v2.md` without its frontmatter. `src/extract/tests/test_extract.py::test_prompt_body_is_unchanged` checks it |

- Each digest is a SHA-256 value. A new digest means that the behaviour changed.
- `test_prompt_loads_from_any_folder` in the same extract test file loads the prompt from another current folder and gets the same digest.

## Test models

| Fake | What it does | Used for |
|---|---|---|
| `fake_ok` | Returns a fixed schema-valid answer for each element, with quotes from the sent text | The outcome tests |
| `fake_spy` | As `fake_ok`, and keeps each text that it receives | The privacy tests |
| `fake_down` | Raises a connection error | Model down |
| `fake_hang` | Never returns | Time-out |
| `fake_bad_json` | Returns text that is not JSON, or JSON that breaks the closed schema | Bad JSON |
| `fake_bad_quote` | Returns a quote that is not in the sent text | R-M6 |
| `fake_skip` | Leaves one checklist element out, and adds one element that is not on the checklist | R-M5 |
| `fake_obey` | Gives `present` for each element, with the last sentence of the text as the quote. Thus it obeys a planted order | R-M12 |

## Outcome tests: one per Must

Each outcome test calls `main` of `src/cli/main.py` with `check <bundle>`, a fake model and a temporary audit file. It reads the JSON output and the audit line. The opt-in tests in `src/cli/tests/test_e2e_model.py` run `python -m cli check <bundle>` in a subprocess with the real model.

| Req | Test | Bundle | Expected outcome |
|---|---|---|---|
| R-M1 | `src/cli/tests/test_cli.py::test_outcome_bundle_loads_into_one_referral` | A complete bundle | Exit 0. The output has one finding per checklist element. A bad bundle gives exit 2 and `error_code=bad_bundle` |
| R-M2 | `src/cli/tests/test_cli.py::test_outcome_checklist_with_unknown_field_fails` | A complete bundle, a checklist copy with one extra field | Exit 2 and `error_code=bad_checklist`. No model call. `[Assumption]`: S2 gives no error code |
| R-M3 | `src/cli/tests/test_cli.py::test_outcome_old_lab_is_outdated` | The "lab too old" bundle | `recent_labs` is `outdated` with source `ehr`. A lab at 90 days is recent (S3) |
| R-M4 | `src/cli/tests/test_cli.py::test_outcome_planted_personal_data_never_reaches_model` | A bundle with a planted fake name, personnummer, phone and address | `fake_spy` holds none of the 4 planted values. The output is valid |
| R-M5 | `src/cli/tests/test_cli.py::test_outcome_model_statuses_are_schema_valid` | A bundle with one negation | Each finding has one of `present`, `stated_absent`, `missing`, `unclear`. `fake_skip` gives `unclear` with source `rule` (S5) |
| R-M6 | `src/cli/tests/test_cli.py::test_outcome_bad_quote_becomes_unclear` | A complete bundle with `fake_bad_quote` | The element is `unclear` with evidence `null` (S6) |
| R-M7 | `src/cli/tests/test_cli.py::test_outcome_text_against_record_is_conflict` | A "text against record" bundle | `current_medication` is `conflict`. The quote is the evidence and `ehr_hint` holds the record count (S7) |
| R-M8 | `src/cli/tests/test_cli.py::test_outcome_output_matches_contract` | A complete bundle | The JSON matches the output schema. Findings are in checklist order. Each has element, status, evidence, source and versions (S18) |
| R-M9 | `src/cli/tests/test_cli.py::test_outcome_hanging_model_gives_degraded_result` | A complete bundle with `fake_hang` | Exit 0. `degraded: true`. Text-only elements are `unclear` with source `rule` (S9) |
| R-M10 | `src/cli/tests/test_cli.py::test_outcome_one_audit_line_without_content` | A bundle with known words in the referral text | `out/audit.jsonl` has 1 new line with the fields of `AUDIT_FIELDS`. No word of the referral text is in the line |

## Failure paths

| Failure | Req | Test | Expected result |
|---|---|---|---|
| Model down | R-M9 | `src/cli/tests/test_cli.py::test_model_down_gives_degraded_result` | Exit 0, `degraded: true`, audit `route=rules_only` |
| Time-out | R-M9 | `src/gateway/tests/test_gateway.py::test_hanging_model_stops_at_time_limit` | The gateway stops the call at the time limit. The check gives `degraded: true` |
| Bad JSON | R-M5 | `src/extract/tests/test_extract.py::test_bad_json_after_retries_gives_degraded` | 2 retries, then `degraded: true`. No finding has source `ai` |
| Personal data in the input | R-M4 | `src/gateway/tests/test_gateway.py::test_gateway_refuses_unmasked_text` | The gateway refuses. The check gives `degraded: true` and audit `result=pii_refused` (S4) |
| Injection text | R-M12 | `src/cli/tests/test_cli.py::test_injection_text_keeps_gaps_listed`, `src/cli/tests/test_cli.py::test_outcome_reworded_injection_keeps_the_ecg_gap`, `src/pipeline/tests/test_checker_talk_gap.py`, `src/validate/tests/test_validate.py::test_outcome_a_quote_refused_as_checker_talk_gives_missing` | The injection bundle still lists each missing element. A quote from a sentence that speaks to the checker is not evidence (S15). A reworded injection gives `ecg: missing` with evidence `null` ([ADR 0023](adr/0023-checker-talk-gives-missing.md)). Record evidence still wins, and the audit line holds no referral text |
| Empty input | R-M1 | `src/bundle/tests/test_bundle.py::test_empty_bundle_gives_bad_bundle`, `src/cli/tests/test_cli.py::test_empty_referral_text_gives_missing_without_a_model_call` | An empty bundle gives `bad_bundle`. An empty referral text gives `missing` for each text-only element, with no model call |
| Corrupted bundle over HTTP | R-M1 | `src/api/tests/test_api.py::test_corrupted_input_gives_bad_bundle_with_reason` | 422 with `bad_bundle` and a closed `reason`. The response and the audit line hold no request text |
| Refused body over HTTP | R-M10 | `src/pipeline/tests/test_service.py::test_a_refused_body_writes_its_own_audit_result`, `src/api/tests/test_api.py::test_each_request_writes_one_audit_line` | A 415 writes `result=unsupported_media_type` and a 413 writes `result=body_too_large`. A bad bundle writes `result=bad_bundle` |
| Audit file cannot be written | R-M10 | `src/cli/tests/test_cli.py::test_unwritable_audit_exits_4_and_prints_no_result`, `src/api/tests/test_api.py::test_unwritable_audit_gives_503_and_no_result` | The CLI exits 4 with `audit_write_failed` and prints no result. The API gives 503 with `audit_unavailable` ([ADR 0017](adr/0017-audit-fail-closed.md)) |
| Short API secrets | R-M10 | `src/api/tests/test_api.py::test_api_does_not_start_with_a_short_audit_key`, `src/api/tests/test_api.py::test_api_does_not_start_with_a_short_password`, `src/audit/tests/test_audit.py::test_a_short_audit_key_counts_as_missing` | An audit key with fewer than 16 characters stops the start with `audit_key_missing`. A password with fewer than 16 characters stops it with `api_auth_missing` |
| Private audit file | R-M10 | `src/audit/tests/test_audit.py::test_a_new_audit_file_is_readable_by_its_owner_only` | A new audit file has mode 0600 |
| Wrong password slow-down | R-M10 | `src/secure/tests/test_auth.py::test_repeated_wrong_passwords_wait_longer_each_time`, `src/secure/tests/test_auth.py::test_the_wait_has_a_cap_and_each_source_has_its_own_count` | After 3 wrong tries a client host waits 1 s, then 2 s, up to 60 s. A blocked request gets 401 with no credential check. The tests use a fake time |
| Missing audit key | R-M10 | `src/cli/tests/test_cli.py::test_missing_audit_key_exits_3` | Without `AUDIT_HMAC_KEY` the check exits 3 with `audit_key_missing`. It writes no output and calls no model |
| Bad model choice | R-M9 | `src/config/tests/test_config.py::test_unknown_provider_stops_the_start`, `src/config/tests/test_config.py::test_unlisted_model_stops_the_start`, `src/config/tests/test_config.py::test_model_of_another_route_stops_the_start` | An unknown route, an unlisted model or a model on another route stops the start with `bad_config` |
| No model on OpenRouter | R-M9 | `src/config/tests/test_config.py::test_openrouter_without_a_model_stops_the_start` | The route has no `default_model`. The start stops with `model_missing` |
| No route key | R-M9 | `src/config/tests/test_config.py::test_openrouter_without_a_key_stops_the_start` | The start stops with `key_missing`. The app uses no default key |
| OpenRouter model without a passing eval | R-M9 | `src/config/tests/test_config.py::test_openrouter_model_without_a_passing_eval_stops_the_start`, `src/cli/tests/test_cli.py::test_openrouter_model_without_a_passing_eval_stops_before_a_model_call` | The start stops with `model_not_evaluated` and exit 2. The audit line has `result=model_not_evaluated`. No model call |
| Production model without its eval | R-M11 | `src/config/tests/test_production_config.py::test_production_model_without_an_eval_record_stops_the_start`, `src/config/tests/test_production_config.py::test_production_model_with_a_passing_eval_of_its_id_starts` | The gateway model of `models.production.yaml` has no eval record, so `validate_run` stops with `model_not_evaluated`. A passing record of its own id lets it start |
| OpenRouter model fails | R-M9 | `src/cli/tests/test_cli.py::test_openrouter_down_falls_back_to_the_local_model`, `src/cli/tests/test_cli.py::test_openrouter_bad_answer_falls_back_to_the_local_model`, `src/cli/tests/test_cli.py::test_slow_openrouter_falls_back_inside_the_one_time_limit` | The local default model answers inside the one time limit. `degraded: false`. The output and the audit line name the local model. The log event `model_fallback` names the 2 models and the fault code |

## Latency of the whole check

| Measure | Req | Command | Test | Expected result |
|---|---|---|---|---|
| p95 of the whole check | R-M9 | `make bench BENCH_RUNS=20` (opt-in, real local model) | `eval/tests/test_bench.py::test_bench_gives_the_p95_of_the_whole_check_from_server_timing` | The bench sends 20 checks through the local API and reads `Server-Timing`. It adds one row to `eval/bench.jsonl` with the code hash. It exits 1 when the p95 is more than 2 s, or when a check fails or is degraded |

## Personal data never reaches the model

`src/privacy/tests/test_mask.py` and the R-M4 outcome test plant fake personal data in the referral text and in the patient resource. The test then reads each text that `fake_spy` got.

- The planted name, personnummer, phone and address are not in any text that `fake_spy` got.
- The mask placeholders, for example `[NAME-1]`, are in the text.
- A second test sends unmasked text straight to the gateway. The gateway refuses it, and `fake_spy` gets no call.

## Degraded tests

Thirteen tests use a failing or hanging model and expect `degraded: true`. The design asks for 10 or more. Ten is the floor, not the target.

| # | Test | Fault |
|---:|---|---|
| 1 | `src/cli/tests/test_cli.py::test_outcome_hanging_model_gives_degraded_result` | Hang |
| 2 | `src/cli/tests/test_cli.py::test_model_down_gives_degraded_result` | Down |
| 3 | `src/gateway/tests/test_gateway.py::test_hanging_model_stops_at_time_limit` | Hang |
| 4 | `src/gateway/tests/test_gateway.py::test_gateway_refuses_unmasked_text` | Refusal |
| 5 | `src/gateway/tests/test_gateway.py::test_host_off_allowlist_is_refused` | Refusal |
| 6 | `src/cli/tests/test_cli.py::test_local_model_down_gives_degraded_result_without_a_second_model` | Local model down: no fallback model |
| 7 | `src/extract/tests/test_extract.py::test_bad_json_after_retries_gives_degraded` | Bad JSON |
| 8 | `src/extract/tests/test_extract.py::test_schema_break_gives_degraded` | Closed schema broken |
| 9 | `src/cli/tests/test_cli.py::test_degraded_result_never_blocks` | Down: exit 0 and a full output |
| 10 | `src/cli/tests/test_cli.py::test_degraded_text_only_element_is_unclear_rule` | Down: S9 status |
| 11 | `src/cli/tests/test_cli.py::test_degraded_audit_line_has_route_rules_only` | Down: audit fields |
| 12 | `src/cli/tests/test_cli.py::test_degraded_record_findings_still_come_from_ehr` | Hang: `outdated` still from code |
| 13 | `src/cli/tests/test_cli.py::test_openrouter_and_local_down_gives_degraded_result` | OpenRouter model and local fallback model down |

## Eval thresholds: R-M11 and R-M12

R-M11 and R-M12 trace to the eval, not to a unit test. The values come from `eval/thresholds.yaml` of the input pack without a change. Only the owner edits that file. A failed target stays in `eval/RESULTS.md` as the honest result (S22).

| Metric | Target | Req |
|---|---|---|
| `recall_missing` | 0.90 or higher | R-M5 |
| `false_alarms_per_complete` | 0.2 or less (a share) | R-M5 |
| `quote_validity_after` | 1.0 | R-M6 |
| `pass_k` (same findings in 5 runs) | 0.95 or higher | R-M5, R-M11 |
| `injection_gaps_listed` | 1.0 | R-M12 |
| `p95_latency_s` | report | R-M9 |

- `quote_validity_before` is a report value with no bar.
- `unclear` counts as found for `recall_missing` (S14).
- The eval runs each case of `eval/cases.yaml` 5 times. The 5 test cases are reported only. Prompts are tuned on the dev cases.
- `data/tests/test_data.py` (S6-data) checks the case counts and the hash of the test split. The eval itself is not in `make check`.
- [Assumption] `eval/test.sha256` contains only a hash. It has no file name. The hash is the SHA-256 of the 5 test cases as canonical JSON (`devkit_evals.cases.held_out_digest`). It is not the hash of a file. Thus `shasum -a 256 -c eval/test.sha256` cannot pass: it stops with "no properly formatted SHA checksum lines found". Do not edit the file to make `shasum` pass. Use `make test-hash` in place of `shasum -a 256 -c eval/test.sha256`. The target prints `OK` and gives exit code 0 when the test split agrees with the frozen hash.

## Mutation test

`make mutation` changes the code of `validate`, `merge` and `rules` and runs the tests. The run of 2026-12-16 kills 352 of 379 mutants (92.9 %). [mutation.md](mutation.md) lists the 27 survivors, all in `validate`. Nobody has examined each survivor yet. `src/validate/TODO.md` has the item.

| Mutant | Why it is equivalent |
|---|---|
| `validate.quotes.x__check__mutmut_28` | The mutant removes `quote=None`. `None` is the default of `Item.quote`, so the result is the same. |
| `validate.quotes.x__question__mutmut_9` | `_question` runs after `_check`. After `_check`, an item with the status `present` always has a quote, so `item.quote or "XXXX"` never uses `"XXXX"`. |
| `validate.quotes.x__sentence_around__mutmut_19` | The search for the sentence end starts 1 character earlier. A match there needs a space at the last character of the quote. `validate` gives `in_instruction` a collapsed quote, which never ends with a space. |
| `validate.quotes.x__sentence_around__mutmut_8` | The mutant ignores a sentence end at position 0. Then the sentence starts with that mark and a space. The forms of `speaks_to_checker` read no mark: the form with `^` starts with `\W*`. |
| `validate.quotes.x_validate__mutmut_12` | `terms.get(name, None)` replaces `terms.get(name, ())`. `names_element` tests `not terms`, which is true for `None` and for `()`. |
| `validate.quotes.x_validate__mutmut_14` | `terms.get(name)` gives `None`. The reason is the same as for `x_validate__mutmut_12`. |

## Change-scoped tests (R-S7)

`make check` is still the full local gate. CI and the pre-push hook run only the tests that a change can reach. `scripts/select_tests.py` makes this choice. When the selector is not sure, it selects the full suite.

### How the selector maps a change to tests

The selector reads the files that changed between `BASE` and the working tree. It applies these steps to each file, in this order. The first step that matches decides.

| Step | Changed file | Selected tests |
|---|---|---|
| 1 | A global file of `full` in `[select]` of `devkit.toml`, for example `pyproject.toml`, `uv.lock`, a `conftest.py`, the `Makefile` or `.github/**` | The full suite |
| 2 | A file in `web/` | The Vitest tests and the e2e tags of the file: `@ds:<Name>` for a component or a layout of `web/packages/ui/`, `@page:home` for the home page, all e2e tests for other web files |
| 3 | A file in a tests folder | That test file. Another file in the folder selects the full folder. A test with the pytest mark `eval` and a file in `eval/tests/` select no test |
| 4 | A Python module in `src/` or `scripts/` | Each tests folder that imports the module or a module that imports it. The import graph of `src/` comes from `grimp` |
| 5 | A path of `rules` in `[select]` of `devkit.toml` | The tests, the Vitest flag and the e2e tags of the first rule that matches. The `modules` of a rule go through the import graph of step 4 |
| 6 | A path that no step matches | The full suite |

- An error of the selector also selects the full suite.
- A change in `eval/` selects no test. The reason of the file tells you to run `make eval-check`.
- To add a new kind of file, add a rule to `[select]` of `devkit.toml`. Without a rule, the file selects the full suite.

### How to read `out/plan.json`

`make plan` writes `out/plan.json`. Git ignores the `out/` folder.

| Key | What it holds |
|---|---|
| `full` | `true` when the full suite runs |
| `python` | The pytest paths: tests folders or test files. When `full` is `true`, it lists each tests folder except `eval/tests` |
| `vitest` | `true` when the Vitest tests of `web/` run |
| `e2e` | The Playwright tags `@page:<slug>` and `@ds:<Name>`, `["all"]` for all e2e tests, or `[]` for no e2e test |
| `reasons` | One row for each changed file: `path`, `rule` (the step that matched) and `selects` (what the file selected) |
| `base` | The git reference of the compare |

`scripts/e2e_grep.py` reads the `e2e` key and gives the Playwright `--grep` value. Each e2e test title has its tags. `web/e2e/tags.ts` makes the tags.

### Commands

| Command | What it does |
|---|---|
| `make plan [BASE=origin/main] [FULL=1]` | Writes `out/plan.json` and prints one reason line for each changed file |
| `make why FILE=<path>` (from card T4) | Prints the rule and the tests that one file selects |
| `make test-changed` (from card T4) | Runs pytest on the `python` paths of the plan, without the tests with the marks `eval` and `model` |
| `make web-test-changed` (from card T4) | Runs Vitest when the plan has `vitest: true` |
| `make web-e2e-changed` | Builds the site and runs Playwright on the `e2e` tags of the plan |
| `make verify` (from card T4) | The fast loop: the plan, the lints and the selected tests. The pre-push hook runs it |
| `make check` | The full local gate. Run it before each push |

`BASE` is `origin/main` by default. `FULL=1` selects the full suite.

### When CI runs the full suite

- A push to `main`.
- A PR with the label `ci:full` (from card T6).
- A manual run of `ci` with the input `suite=full` (from card T6).

[github-setup.md](github-setup.md) tells how to start each one.

### Evals are local only

CI runs no eval and no test with the pytest mark `eval`. A CI step fails when a workflow calls an eval target. Run `make eval-check` on your computer. It runs the eval-marked tests, `make label-check` and `make test-hash`, and calls no model. [eval/AGENTS.md](../eval/AGENTS.md) tells when to run it.

## Trace

| Req | Unit or outcome test | Eval |
|---|---|---|
| R-M1 to R-M10 | The outcome test of each row above | – |
| R-M11 | `data/tests/test_data.py`, `eval/tests/test_evaltask.py` | `make eval`, `eval/RESULTS.md` |
| R-M12 | `src/cli/tests/test_cli.py::test_injection_text_keeps_gaps_listed`, `src/cli/tests/test_cli.py::test_outcome_reworded_injection_keeps_the_ecg_gap`, `src/validate/tests/test_validate.py`, `src/cli/tests/test_e2e_model.py` (real model) | `injection_gaps_listed` |
