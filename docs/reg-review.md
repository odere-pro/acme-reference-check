---
description: "Written answers to the regulation rules that a person must review, each with file and line cites."
tags: [regulations, docs]
timestamp: 2026-12-09T23:55:00Z
---

# Regulation review answers

**Bottom line:** this file answers the rows for a person to review (REVIEW) of `make regcheck REG=all` from the code and the spec. Each answer cites `path:line#hash`, and `python -m devkit_regcheck drift --app .` marks an answer stale when a cited line changes. An answer is not a claim of compliance. QA/RA confirms each answer before real data.

| Field | Value |
|---|---|
| Reader | `devkit_regcheck`: a row `\| RULE-ID \| answer \|` with 20 characters or more gives ANSWERED |
| Drift check | `uv run python -m devkit_regcheck drift --app .` |
| Owner of the open parts | QA/RA |

## Answers from the code

| Rule | Answer | Open part |
|---|---|---|
| GDPR-08 | No output acts without a person. The CLI prints the findings and exits 0, and it has no send, reject or page path `src/cli/main.py:75#d63ffb9c`. The spec says that the check never blocks the send `spec/02-compiled-spec.md:42#4d7eb1e8`. The GP decides each finding | The EHR screen is not built. Open: a usability test of the target screen |
| AIA-02 | No action exists to confirm. The output is a list of findings only, and the contract refuses an unknown field `src/pipeline/contract.py:17#8a991758`. The red line CL-3 keeps the send with the GP `spec/03-regulations.md:90#12a0878c` | Open: the target product must keep each action behind the GP |
| OWASP-05 | Code checks each model answer. The extract step parses the reply against a closed schema and retries a bad reply `src/extract/step.py:97#cefdd942`. The validate step keeps a quote only when it is in the sent text and not in a sentence to the checker `src/validate/quotes.py:46#b2e9da17`. A `present` question needs a question mark `src/validate/quotes.py:53#81f41418` | None for the prototype |
| OWASP-06 | The call count is limited: 2 retries, thus 3 calls per check `src/extract/step.py:18#540096e3`, inside one deadline of 10 s `src/gateway/door.py:15#57b7338a`. The masked referral text is limited to `MAX_TEXT_CHARS` characters `src/pipeline/wiring.py:34#32bf667b`. A longer text gets no model call and gives the rules-only result with `text_too_long` | Open: QA/RA confirms the limit of 8,000 characters on real referral lengths |
| MDR-04 | The check gives no diagnosis, test, urgency or treatment, so a finding does not show a device fault. The spec routes the intended purpose and the MDR status to QA/RA `spec/02-compiled-spec.md:65#dc2c64f9` | Open: no route from a suspected device fault to QA/RA exists |
| MDR-05 | Each of the 4 hazards has a test or an eval case. Missed gap: the recall threshold `eval/thresholds.yaml:5#5ed66fdc`. False alarm: the false-alarm threshold `eval/thresholds.yaml:8#abbca34b`. Invented evidence: the quote threshold `eval/thresholds.yaml:14#98f240ed`. Injected text: case-19 `eval/cases.yaml:181#c69b2162` and its threshold `eval/thresholds.yaml:20#f0caab24` | The hazard list is short, 4 rows `spec/03-regulations.md:75#60c1cfb4`. Open: a full hazard analysis |
| ISO14971-04 | A model or prompt change needs a new eval run (red line CL-9) `spec/03-regulations.md:96#ea74f780`. The results file holds a code hash of `src/`, `models.yaml` and the prompt, and a test fails when the hash is old `scripts/tests/test_results_fresh.py:14#8910a025` | Open: no step reviews the hazard list itself when the model changes |
| IEC62366-04 | One wrong use is known: trust without a check. False alarms can kill trust `spec/02-compiled-spec.md:47#7cfde73f`, and each finding shows its evidence and its source `src/pipeline/contract.py:9#8a991758`. A wrong `unclear` from the question-mark rule shows a flag and does not hide a gap | Open: a list of wrong uses from a usability test |
| EHDS-02 | No. The prototype writes its own audit file only `src/audit/line.py:124#11a315ee`. The target product writes an EHR AuditEvent for each read, joined through the HMAC patient reference ("Logging under PDL" in `docs/architecture.md`) | Open: not built |

## Answers that need a decision by Acme

These rows ask for a policy, a contract or a person. The code cannot answer them. Each answer says "Not decided. Gate before real data. Owner: QA/RA" and gives the fact that the code shows.

| Rule | Answer | Open part |
|---|---|---|
| PDL-04 | Not decided. Gate before real data. Owner: QA/RA. The prototype reads one file as the fixed user `cli-user` `src/cli/main.py:23#f57e64d6`, and it has no service account. The target reads FHIR with the token of the GP and no standing read `docs/architecture.md:144#aab3fe8e` | Open: the access design of the EHR |
| EHDS-03 | Not decided. Gate before real data. Owner: QA/RA. The check shows only data from the bundle of the referral. The target reads with the token of the GP, so the EHR applies its own access rules `docs/architecture.md:144#aab3fe8e` | Open: a test against the EHR access rules |
| OSL-03 | Not decided. Gate before real data. Owner: QA/RA. No supplier sees record text in this build: the default model runs on the laptop `models.yaml:30#6c5a81b1`, and the OpenRouter routes get synthetic text only. The record never goes to the model | Open: a contract or a DPA with a duty of secrecy for the AI Gateway supplier |
| GDPR-09 | Not decided. Gate before real data. Owner: QA/RA. No real data is planned in this build. If real data is allowed, a DPIA and the PDL access log become release gates `docs/architecture.md:197#f6a28376` | Open: the DPIA |
| HSLF-04 | Not decided. Gate before real data. Owner: QA/RA. The check writes one content-free line per check to a local file `src/audit/line.py:124#11a315ee`. No person and no runbook reviews the file | Open: the reviewer, the interval and the runbook |
| HSLF-05 | Not decided. Gate before real data. Owner: QA/RA. The audit file grows with no retention period and no rotation `src/audit/line.py:126#e5cccc0e` | Open: the retention period and who sets it |
| NIS2-04 | Not decided. Gate before real data. Owner: QA/RA. The Monitor section names each alarm from the audit fields `docs/architecture.md:168#752b0420`. No path from an alarm to the incident process exists, and no outage runbook exists | Open: the incident path and the outage runbook |
| ISO14971-03 | Not decided. Gate before real data. Owner: QA/RA. The hazard table has a control and a test for each hazard `spec/03-regulations.md:75#60c1cfb4`. No person has accepted the residual risk | Open: the risk acceptance record |
| IEC62366-03 | Not decided. Gate before real data. Owner: QA/RA. No user has tried an output screen, because no screen is built. The web page R-S1 is cut `spec/02-compiled-spec.md:119#af10ad97` | Open: a usability test with GPs |
