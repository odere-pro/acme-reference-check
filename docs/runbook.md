---
description: "The alerts, the incident path, the outage steps, the audit review, the restarts and the time source of the referral check."
tags: [runbook, docs]
timestamp: 2026-12-14T19:25:11Z
---

# Runbook

**Bottom line:** each alarm of the Monitor table in `docs/architecture.md` has a threshold, a severity and a receiver. A High alarm starts the incident path. A personal data breach starts the 72 h clock of the GDPR. A new models file or a new key needs a restart. Each value with `[Assumption]` waits for QA/RA or the operations team.

| Field | Value |
|---|---|
| Requirement | R-M10 |
| Regulations | NIS2-04, HSLF-04, HSLF-05 in `docs/reg-review.md` |
| Source | `docs/architecture.md` (Monitor and Roll back), `docs/guardrails.md`, [ADR 0011](adr/0011-configuration.md), [ADR 0014](adr/0014-resilience-policy.md), `src/audit/line.py` |
| Status | Prototype. [ops/alerts.yaml](../ops/alerts.yaml) holds the alert rules of the alarms that read a metric of the code. No Alertmanager is set up yet |

## Alert table

Each alarm reads a field of the audit line in `src/audit/line.py`, or a source that the Monitor table marks as `expected`. An alert holds the alarm name, the counts and the codes. An alert holds no referral text and no record text (hard rule 4).

| Alarm | Field | Threshold | Severity | Receiver |
|---|---|---|---|---|
| Degraded rate per day | `degraded` | More than 5 % of the checks in one day `[Assumption]` | Medium | The on-call operator `[Assumption]` |
| Route mix | `route` | 1 line with a route other than the AI Gateway route | High | The on-call operator and information security `[Assumption]` |
| Failure codes | `result` | 1 `pii_refused` line, or 5 `error` lines in 15 min `[Assumption]` | High | The on-call operator `[Assumption]` |
| Latency p95 per day | `latency_ms` | More than 2 s for one day | Medium | The owner `[Assumption]` |
| Findings per check | `n_findings` | A change of the weekly mean by more than 20 % `[Assumption]` | Low | The owner and QA/RA `[Assumption]` |
| Versions in use | `rules`, `prompt`, `model` | 1 line with a version that no release record names | High | The owner and QA/RA `[Assumption]` |
| Daily probe | expected: 5 golden cases each morning | 1 probe case that does not give its label | High | The owner `[Assumption]` |
| Return rate of referrals | expected: from the receiving unit | No fall from the baseline of 1 in 5 `[Brief]` after 3 months | Low | QA/RA `[Assumption]` |

- **Severity:** High starts the incident path at once. Medium gets a ticket and a review on the next work day. Low goes to the monthly review of the owner and QA/RA.
- **Rules:** [ops/alerts.yaml](../ops/alerts.yaml) has one Prometheus rule for each alarm that reads a metric of the code. Each rule has the severity and the receiver of this table and names the [incident path](#incident-path). `ops/tests/test_alerts.py` checks the rules against this table. The daily probe and the return rate have no rule yet.
- **Receiver:** the operations team names a person or a rota for each receiver before a deployment. Until then, each receiver is `[Assumption]`.

## Incident path

Use this path for each High alert, for each outage that a GP sees, and for each possible breach of personal data. This path closes the decision part of NIS2-04: each alert follows this path (decision S29). [ops/alerts.yaml](../ops/alerts.yaml) holds the alert rules. No Alertmanager sends an alert yet. The decision applies to the synthetic prototype only. Real data needs a new decision.

1. **Find.** The receiver reads the alert. The receiver opens an incident record with the alarm name, the time and the request IDs. The record holds no referral text.
2. **Contain.** When the model step is the cause, turn the model step off ([Roll back](#roll-back)). When a route other than the AI Gateway route sends data, stop the service.
3. **Assess.** Find out which data the service sent and to which host. Use the audit lines and the request IDs. Do not copy record text into the incident record.
4. **Tell.** For a possible breach of personal data, tell information security at once. Assess the breach with the data protection officer within 72 h. 72 h is the GDPR limit to tell the supervisory authority. The source is `docs/guardrails.md`, the full-stack developer row. The clock starts when the team first knows of the breach. Write that time in the incident record.
5. **Report.** For a significant incident, the operations team follows the NIS2 report process of the company `[Assumption]`.
6. **Recover.** Fix the cause. Run `make eval` or the daily probe before the model step goes on again.
7. **Learn.** Write the cause and the fix in the incident record. Add a test or an alert when one was missing.

## Outage runbook

The check never blocks the send. When a part fails, the GP still sends the referral.

| Symptom | Check | Do |
|---|---|---|
| Each result has `degraded: true` | The `result` codes of the audit lines: `time_out`, `circuit_open`, `model_error` | Check the model route. The GP still sees the gaps that code finds. When the route does not come back in 30 min `[Assumption]`, turn the model step off |
| The API gives 503 on each check | The audit sink: the disk and the `out/` folder of the daily audit files | Free the disk or correct the path. The check gives no result without an audit line |
| The API does not start | The exit code and the code on stderr, for example `audit_key_missing`, `key_missing` or `api_auth_missing` | Set the missing value in the environment and start again. See `docs/usage.md` for each code |
| The API does not answer | The process and the port | Start the process again. A restart resets the breakers |

### Roll back

- In the target product, one flag turns the model step off. Then each check gives the rules-only result with `degraded: true`.
- The prototype has no flag yet. Until the flag exists, stop the API. The GP sends the referral without the check.

## Audit log review

| Item | Value |
|---|---|
| Who reviews | The owner (decision S24 in `spec/02-decisions.md`) |
| Interval | Each week (HSLF-04, decision S24) |
| What the person reviews | The access by each `user`, the `result` codes, and lines that no request ID explains |
| Retention | 10 years, as in PDL practice (HSLF-05, decision S25). Each UTC day has its own audit file ([ADR 0021](adr/0021-daily-audit-file.md)). No job moves or deletes a file, and no store exists yet |
| Record | The reviewer writes the date, the scope and the result of each review. The record holds no record text |

These values apply to the synthetic prototype only (decision S23). Real data needs a new decision on the reviewer, the interval and the retention.

## Restart steps

ADR 0011 decides "no reload". The service reads the models file and the keys one time, at the start. A change needs a restart.

| Change | Steps |
|---|---|
| New models file | 1. Run `make eval` for each new or changed model. 2. Write the eval record in the models file. 3. Run `make check`. 4. Stop the service. 5. Start the service |
| New route key, such as `AI_GATEWAY_API_KEY` | 1. Put the new key in the environment. 2. Stop the service. 3. Start the service. 4. Remove the old key at the route |
| New API password | 1. Put the new value of `REFGAP_API_PASSWORD` in the environment. 2. Stop the service. 3. Start the service. 4. Give the new value to each client |
| New audit key | 1. Put the new value of `AUDIT_HMAC_KEY` in the environment. 2. Stop the service. 3. Start the service. 4. Write the time of the change in the audit review record. The new key gives a new patient hash, so lines before and after the change do not join |

- A restart resets the circuit breakers (ADR 0014). The start sends one warm-up call to the model. Send checks only after `GET /ready` gives 200.
- Do not change a key while the service runs. The service does not read the new value.

## Time source

- The audit `ts` comes from the wall clock of the host. No fact uses the wall clock: the lab age uses the referral date.
- Run the Network Time Protocol (NTP) on the host. A host clock that is wrong gives a wrong audit `ts`, and the audit review then cannot order the lines.
- The prototype does not use a trusted time source.
