---
description: "The agent review of the code at b709559: ranked findings, the proof of each finding, and the slice plan for the fixes."
tags: [record, docs]
timestamp: 2026-12-14T19:30:00Z
---

# Agent code review of December 2026

**Bottom line:** this is an agent review, not the review of a person. It found 3 High, 10 Medium and 3 Low findings in the code at `b709559`. The High findings are an unmasked name to a remote model, a time-out that hides a code fault, and retention settings that OpenRouter never gets. Fix them first, with slices 1 to 3.

| Field | Value |
|---|---|
| Reviewer | Claude Code, an agent. No person reviewed this report |
| Date | 2026-12-14 |
| Scope | `src/` (focus: `src/secure/`, `src/resilience/`, the gateway, the API auth and TLS), `eval/`, `scripts/` |
| Code | `origin/main` at `b709559` |
| Method | 4 parallel agent reviews (Python, silent failures, security, compliance), then a proof of each finding by the review agent |
| Kept | Only findings with a proof: a script run or a code path that the reviewer read and traced. Nits that `make check` finds are not in this report |

## Findings

The requirement IDs come from `spec/02-compiled-spec.md`. The "subtly-wrong" numbers refer to the four faults of the house rules.

| # | Severity | File and line | Finding | Evidence | ID |
|---|---|---|---|---|---|
| 1 | High | `src/privacy/mask.py:54-58` | The known-identity match is case-sensitive and needs the exact spaces. `find_pii` uses the same pattern, so the gateway does not refuse the text | With the name "Andersson", `mask("PATIENT ANDERSSON and Andersson")` gave `PATIENT ANDERSSON and [NAME-1]`, and `find_pii` gave `[]`. "Anna  Andersson" (two spaces) stayed unmasked. The CLI allows the `openrouter` route, so the name can go to a remote host | R-M4 |
| 2 | High | `src/resilience/limit.py:15-19` | The worker thread catches only `OSError`, `RuntimeError` and `ValueError`. Any other error kills the thread. The caller then waits the full limit and gets `time_out`, and the breaker counts a fault | `call_with_limit` with a function that raises `TypeError` and a limit of 0.5 s gave `TimedOut` after 0.50 s. Python printed a raw traceback to stderr, outside the JSON log | R-M9 |
| 3 | High | `src/gateway/clients.py:25-33`, `src/config/schema.py:23`, `src/config/schema.py:57` | The `provider` settings of `models.yaml` (`data_collection: deny`, `zdr: true`, `order`, `allow_fallbacks: false`) are read into the config and never sent. OpenRouter does not get the retention limits that the heritage of each model states | No code outside `src/config/schema.py` reads `route.provider` or `entry.provider` (grep of `src/` and `eval/`) | R-S2 |
| 4 | Medium | `src/bundle/adapter.py:51-53`, `src/bundle/adapter.py:71`, `src/rules/record.py:29` | A valid FHIR `authoredOn` with a time, or a partial date such as "2026-12", stops the check with `TypeError`. The result is `error`, not `bad_bundle`. `_labs` also takes the date in the offset of the lab, not in one zone (subtly-wrong #1) | `authoredOn="2026-12-01T10:00:00+01:00"` gave "unsupported operand type(s) for -: 'datetime.datetime' and 'datetime.date'". `authoredOn="2026-12"` gave the same error for `str`. The synthetic data uses `YYYY-MM-DD` only, so no test shows this | R-M1 |
| 5 | Medium | `src/rules/record.py:29-30` | A lab with a date after the referral date counts as recent. The age is negative, and a negative age is never over the limit | A bundle with referral date 2026-12-01 and lab date 2027-03-01 gave `recent_labs` with `outdated=False` | R-M3 |
| 6 | Medium | `src/gateway/door.py:89-93`, `src/gateway/clients.py:27-28`, `src/pipeline/wiring.py:29-31` | A missing key at call time shows as `model_error`. The retry waits and tries again 2 times, and the breaker counts each fault. `key_missing` never gets to the log or the audit line | With no keys and the remote model of `models.yaml`, the factory ran 3 times for the remote model. The events were `model_retry reason=model_error` 2 times, then `model_fallback`. `preflight` stops this in the API and the CLI. The eval task (`eval/evaltask/task.py:40`) does not call `preflight` | R-M10 |
| 7 | Medium | `src/gateway/clients.py:52-56`, `src/pipeline/wiring.py:29-31` | Each `AgentRunError` becomes `model_error`. A wrong key (401), an unknown model (404) and a refused connection look the same. Each is tried again with backoff and counts as a breaker fault, and no log line gives the cause | `complete` raises `RuntimeError(model_error)` for each `AgentRunError`. `RETRY_TABLE` gives `model_error` the value `BACKOFF` | R-M9 |
| 8 | Medium | `src/pipeline/service.py:80-81`, `src/api/app.py:104-106` | The catch-all handlers keep no cause. The pipeline writes `result=error` with no error type. The API handler writes no log line and no audit line | A `prepare` that raised `KeyError` gave one audit line and one `check_done` event, both with `result=error` and no other field. Finding 4 goes through this path | R-M10 |
| 9 | Medium | `src/resilience/limit.py:21`, `src/api/app.py:88` | Each time-out leaves the model call running in a daemon thread. No limit stops the threads from piling up, and the API has no cap on checks in progress | 5 calls with a limit of 0.01 s on a blocked function left 5 more live threads | R-M9 |
| 10 | Medium | `src/resilience/breaker.py:58-62` | `success()` closes the breaker in each state. A slow call that started before the breaker opened closes it when it ends, before the cool-down | On a fake clock: one call starts, 2 other calls fail and the state is `OPEN`. The first call then succeeds and the state is `CLOSED` | R-M9 |
| 11 | Medium | `src/resilience/breaker.py:47-61`, `src/observe/log.py:49` | A breaker that opens, goes half-open or closes writes no event. The API allows one local model, so `first_good` writes no `model_fallback` event. The only sign is `check_done result=circuit_open`. The `model_retry`, `model_fallback` and `audit_write_failed` events use INFO, so `REFGAP_LOG_LEVEL=warning` removes them | `breaker.py` has no `event` call. `src/api/guard.py:37-39` refuses each non-local route, so `attempts` gives one step | R-M9 |
| 12 | Medium | `src/config/loader.py:21`, `src/config/loader.py:115-121` | The eval gate checks the `openrouter` kind only. The production model `ai_gateway/gemma4:e4b` (kind `openai_compatible`) starts with no eval record. The evaluated model is `gemma4:e4b-mlx`, which is a different build | `validate_run` with `models.production.yaml` and `eval=None` passed. `EVALUATED_KINDS = frozenset({"openrouter"})` | R-M11 |
| 13 | Medium | `docs/reg-review.md` | 18 answers of the regulation review cite lines that changed or that are gone. `devkit_regcheck review` cannot pass. `make check` does not run it | `uv run python -m devkit_regcheck review --app .` gave exit 1, "stale: 18" | R-M10 |
| 14 | Low | `src/audit/line.py:38-42`, `src/secure/auth.py:45-47` | The audit HMAC key and the API password have no minimum length. A 1-character key gives a patient hash that is easy to break | `audit_key("x")` gave a key of 1 byte | R-M10 |
| 15 | Low | `src/secure/auth.py:87-96` | The API does not slow down or limit wrong passwords. The refusal event has no source | Each refused request gives one `unauthorized` event with a reason only | R-M10 |
| 16 | Low | `src/audit/line.py:146-150` | The audit file opens with the default file mode, mostly 0644, at a path relative to the working folder | `write_line` uses `path.open("a")` with no mode | R-M10 |

### Earlier findings: the result of the check

The earlier review, which was stopped, gave 5 findings. This review checked each one against `b709559`.

| Earlier finding | Result |
|---|---|
| High: an unexpected error type in the model thread gives `time_out` and a breaker fault | Confirmed. Finding 2 |
| High: a missing key gives `model_error`; `key_missing` never gets to the audit line | Confirmed, but Medium. `preflight` stops it in the API and the CLI. Finding 6 |
| Medium: the catch-all handlers give `internal_error` with no log line | Confirmed, with a correction: the pipeline writes `check_done result=error`, but with no cause. Finding 8 |
| Medium: timed-out model calls pile up in threads | Confirmed. Finding 9 |
| Medium: breaker state changes are not logged | Confirmed. Finding 11 |

### Dropped claims

The agents gave more claims. This review dropped each claim that had no proof or that a document already records:

- A route of kind `openai_compatible` with no `key_env` lets the client read `OPENAI_API_KEY`. No route has this form, and the owner uses OpenRouter only.

- The eval gives "Overall: PASS" with the dev split below 0.95. `spec/TODO.md` and decision S22 already record this.
- The injection metric passes when a case has no gap. Case-19, the one injection case, has the gap `ecg`, so the metric is not empty today.
- The eval cost shows a cost of 0 when no tokens are measured. The results file marks this with `tokens=not_measured`.
- The site build can divide by 0 or fail on `next()`. No current data gets to these paths.
- The audit line is built outside the `try` of `_outcome`, so an audit field error gives a 500. No agent made this happen.
- A failed half-open trial gives `circuit_open`, not `model_error`. `src/pipeline/tests/test_breaker.py` asserts this, so it is the design.

### Checks that the agents ran and found clean

- **Open paths.** Only `GET /health` is open. `/docs`, `/openapi.json`, `OPTIONS`, `//health` and `/health/` need the password. The websocket scope closes with code 1008.
- **Password check.** `hmac.compare_digest` checks the user and the password. Both fields have `repr=False`.
- **Body size.** A 3 megabytes (MB) chunked body with no `Content-Length` gave 413.
- **Key fallback (subtly-wrong #4).** No default key or password. An empty audit key, user or password stops the start.
- **Remote routes.** `refuse_remote` refuses a route that is not local.
- **Logs and traces.** Each log field must match a token pattern. The traces use `include_content=False`. `make privacy-check` found 0 personal data and 0 secrets.

## Slice plan

Each slice is one branch and one PR, with 300 production lines or less and one requirement ID. Write the first test, see it fail, then change the code. The slices are in the order of the fixes. `python -m devkit_lints.slice_check --plan` checked this plan.

<!-- slice-plan: start -->
Budget from devkit.toml [slice]: 300 lines, 1 requirement ID for each slice.

## Slice 1: mask a known identity in each case and spacing

- Goal: finding 1. Match a known name in each letter case and with any spaces, in `mask` and in `find_pii` (R-M4).
- Files: `src/privacy/mask.py`, `src/privacy/tests/test_mask.py`, `src/gateway/tests/test_gateway.py`
- First test: an outcome test sends "PATIENT ANDERSSON" and "Anna  Andersson" through the gateway with the fake model. The fake model gets no name, and the masked text holds `[NAME-1]`.
- Line estimate: 20
- Explain: compile the known-identity pattern with `re.IGNORECASE` and change each space in a value to `\s+`.

## Slice 2: end the wait at once on a code fault

- Goal: finding 2. An error of an unexpected type in the model thread ends the wait at once with `model_error`, and the breaker does not count it (R-M9).
- Files: `src/resilience/limit.py`, `src/resilience/tests/test_limit.py`, `src/pipeline/tests/test_breaker.py`
- First test: a fake client raises `TypeError`. The check gives a degraded result with failure `model_error` in less than the limit, and the breaker stays closed.
- Line estimate: 40
- Explain: catch each `Exception` in `work` and put a marker for a code fault in the box. Raise an error type that the breaker does not count.

## Slice 3: send the provider settings to OpenRouter

- Goal: finding 3. Send the `provider` settings of the route and of the model in each OpenRouter request (R-S2).
- Files: `src/gateway/clients.py`, `src/gateway/tests/test_gateway.py`
- First test: a client for the `openrouter` route, built with a fake HTTP transport, sends a request body with `provider.data_collection == "deny"` and `provider.zdr == true`.
- Line estimate: 30
- Explain: merge the route settings and the model settings into `extra_body`. Refuse a route that states `zdr` when the client cannot send it.

## Slice 4: read each FHIR date form of a referral and a lab

- Goal: finding 4. Convert a dateTime to one zone (UTC) before the date is taken. Refuse a partial date with `bad_bundle` (R-M1).
- Files: `src/bundle/adapter.py`, `src/bundle/tests/test_bundle.py`
- First test: bundles with `authoredOn` "2026-12-01T10:00:00+01:00", "2026-12" and a lab "2026" go through `run_check`. The first gives a result, and the other two give `bad_bundle`.
- Line estimate: 35
- Explain: one helper turns a FHIR date or dateTime into a `date` in UTC or raises `BadBundle`.

## Slice 5: flag a lab dated after the referral

- Goal: finding 5. A lab with a date after the referral date is not recent (R-M3).
- Files: `src/rules/record.py`, `src/rules/tests/test_record.py`
- First test: a referral dated 2026-12-01 with a lab dated 2027-03-01 gives `recent_labs` with `outdated=True`, or a new flag that the owner picks.
- Line estimate: 15
- Explain: the owner decides between `outdated` and a new status before the build.

## Slice 6: keep the cause of each failure in the audit line

- Goal: findings 6, 7 and 8. A missing key gives `key_missing`. A wrong key or an unknown model is not tried again and is not a breaker fault. The catch-all handlers log the error type, and the API handler writes an audit line (R-M10).
- Files: `src/gateway/door.py`, `src/gateway/clients.py`, `src/pipeline/wiring.py`, `src/pipeline/service.py`, `src/api/app.py`, the tests of these folders
- First test: a check with a remote model and no keys gives an audit line with `result=key_missing`, and the fake factory runs one time.
- Line estimate: 120
- Explain: map the `ModelAuthenticationError` and `ModelNotFoundError` types of pydantic-ai to closed codes. Log the error type, never the message.

## Slice 7: cap the model calls in progress

- Goal: finding 9. Limit the live model threads and the checks in progress. A check over the cap gets a degraded result at once (R-M9).
- Files: `src/resilience/limit.py`, `src/resilience/config.py`, `src/api/app.py`, the tests of these folders
- First test: use a cap of 2 and a blocked fake model. The third check gives a degraded result at once, and 2 threads stay live.
- Line estimate: 70
- Explain: a semaphore around `call_with_limit`, released when the worker thread ends, not when the caller stops the wait.

## Slice 8: make the breaker state exact and visible

- Goal: findings 10 and 11. A late success does not close an open breaker. Each state change writes an event: WARNING when the breaker opens, information (INFO) when it closes. The outage events use WARNING (R-M9).
- Files: `src/resilience/breaker.py`, `src/pipeline/wiring.py`, `src/pipeline/trail.py`, `src/resilience/tests/test_breaker.py`, `src/pipeline/tests/test_breaker.py`
- First test: on a fake clock, a call starts, 3 other calls fail, then the first call succeeds. The breaker stays open, and the log at level warning holds one `breaker_open` event with the model name and no content.
- Line estimate: 60
- Explain: `success()` closes only a breaker in the state that let the call start. The breaker takes a callback for each state change, so `resilience` does not import `observe`.

## Slice 9: gate each production model on its eval record

- Goal: finding 12. Require an eval record for each route that is not local, and match the model id of the record (R-M11).
- Files: `src/config/loader.py`, `src/config/tests/test_production_config.py`, `models.production.yaml`
- First test: `validate_run` on `models.production.yaml` with no eval record raises `model_not_evaluated`.
- Line estimate: 30
- Explain: change `EVALUATED_KINDS` to each kind except `ollama`. The production model then needs an eval run before it starts.

## Slice 10: renew the stale regulation answers

- Goal: finding 13. Update the 18 stale citations in `docs/reg-review.md` so that `devkit_regcheck review` exits 0 (R-M10).
- Files: `docs/reg-review.md`
- First test: `uv run python -m devkit_regcheck review --app .` exits 0.
- Line estimate: 0
- Explain: documents only, no production lines.

## Slice 11: secure the local API secrets and the audit file

- Goal: findings 14, 15 and 16. Refuse an audit key or a password with fewer than 16 characters, slow down wrong passwords, and write the audit file with mode 0600 (R-M10).
- Files: `src/audit/line.py`, `src/secure/auth.py`, the tests of these folders
- First test: `create_app` with a 1-character audit key stops with `audit_key_missing`, and a new audit file has mode 0600.
- Line estimate: 60
- Explain: the minimum length goes in a named constant, and the slow-down uses the injected clock.

## Slice 12: list each Must with its test

- Goal: the open item of `spec/TODO.md`: no command lists each Must with its status. Add `make trace` that lists each Must ID of the spec with its tests.
- Files: `scripts/trace.py`, `scripts/tests/test_trace.py`, `Makefile`, `spec/TODO.md`
- First test: use a fixture spec with 2 Musts and a mark for one of them. The command lists one Must as "no test" and exits 1.
- Line estimate: 90
- Explain: the command reads the `pytest.mark.req` marks with `ast`, not with a test run.
<!-- slice-plan: end -->
