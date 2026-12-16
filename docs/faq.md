---
description: "Questions that a GP, an AI engineer and a tech lead ask about the work with the tool, with short answers and sources."
tags: [docs, presentation]
timestamp: 2026-12-10T13:00:00Z
---

# Questions and answers

**Bottom line:** each answer is short and names its source file. A number in an answer comes from that file. Where the answer is not known, the answer says so.

## General practitioner (GP)

**When does the check run?**
When you sign the draft referral in the electronic health record (EHR). The EHR sends the referral and your record to the check, and the findings card opens before the send. In this prototype the sign hook is an assumption, and a person runs the check with the CLI or the API. Source: `docs/architecture.md`, "Integration".

**What does the findings card show?**
One row for each element that the cardiology clinic needs: the clinical question, the current medicines, the electrocardiogram (ECG) and the recent labs. Each row has a status and its evidence: a quote from your text or a date from the record. Source: `docs/usage.md`, "What the service does".

**What do I do with each status?**
`present` needs no action. For `missing` or `unclear`, add the element or make the text clear, or send the text as it is. For `conflict`, your text says absent and the record has an active item, so you decide which fact is true. For `outdated`, the newest lab is older than 90 days. Source: `docs/usage.md`, status table.

**Can I send with a gap?**
Yes. The check never blocks the send. You decide. Source: architecture decision record (ADR) 0002.

**Does the tool tell me what to do?**
No. It lists the elements that the referral does not have. It gives no diagnosis, test, urgency or treatment. Source: `README.md`, "Intended purpose".

**Can I trust a finding?**
Each finding shows its evidence. A finding from the model has the source `ai`, and code checks that its quote is in your text. The record wins for facts. Source: `docs/usage.md`, `src/validate/AGENTS.md`.

**What if the AI is down or slow?**
After 10 s or less you get the rules-only result. Each text element is `unclear`, and the card says `degraded`. The record findings stay. Source: ADR 0002, `docs/guide-models.md`.

**Does it slow me down?**
The target is a result in 2 s or less at the 95th percentile (p95) on a warm model. The model step has a hard limit of 10 s. Source: ADR 0002, `eval/RESULTS.md`.

**Does my patient data go to the cloud?**
Not in this prototype: the model runs on the local machine, and the mask removes personal data before the gateway. Source: `src/privacy/mask.py`, `models.yaml`.

## AI engineer

**How do I run one check?**
Run `make run BUNDLE=data/synthetic/bundle-08.json` or `uv run refgap check data/synthetic/bundle-08.json`. You need Ollama with the default model and the audit key. Add `REFGAP_LOG_LEVEL=info` to see the model, the route and the time of each call. Source: `README.md`, `docs/guide-models.md`.

**Which model, and why?**
`gemma4:e4b-mlx` on the local Ollama, by default. It passed each threshold, costs 0 dollars (USD) and keeps the data on the machine. On request, a run can use 1 of 3 OpenRouter models that passed the eval, on synthetic data only. When that model fails, the local model answers. Source: `spec/04-models.md`, `models.yaml`, ADR 0007.

**How do I change the model?**
Set `REFGAP_PROVIDER` and `REFGAP_MODEL`, or the CLI options `--provider` and `--model`. To add a model, edit `models.yaml` and run `make eval` again. An OpenRouter model needs an `eval` record with `result: pass`. No model name is in the code. Source: `docs/guide-models.md`, `src/config/AGENTS.md`.

**How do I change the prompt?**
Replace the prompt file in `src/extract/prompts/` with a file of the next version, and set `PROMPT_VERSION` in `src/extract/step.py` to it. Then run `make eval`. A new prompt version stops each OpenRouter model until a new eval run passes. Source: `docs/guide-models.md`, "After each model change".

**How do I run the eval?**
Run `make eval` with the arguments in `eval/AGENTS.md`. It uses the real model and 5 runs of each case of `eval/cases.yaml`, and it writes `eval/RESULTS.md`. `make check` fails when the code hash of `eval/RESULTS.md` is not the hash of the current code. Source: `eval/AGENTS.md`.

**How do you evaluate a model that is not deterministic?**
The eval uses the labelled cases of `eval/cases.yaml`, 5 runs each, a rules-only baseline and 5 held-out cases. `pass_k` needs each run of a case to pass. The intervals are wide, and the page says so. Source: `eval/RESULTS.md`.

**How do I look at a case?**
Open the data set explorer of the site and select the row of the case. It shows the masked referral, the record and the FHIR bundle. The bundle file is `data/synthetic/bundle-NN.json`, and `eval/cases.yaml` has its labels. Do not change a bundle or a label to get a pass. Source: `data/AGENTS.md`, `eval/AGENTS.md`.

**How do I test with the real model?**
Run `make test-model`. `make test` and `make check` use the fake model and skip these tests. Source: `AGENTS.md`, hard rule 7.

**What about prompt injection?**
The referral text is data inside tags. Code refuses a quote from a sentence that speaks to the checker. The rules still list the gaps. Source: `src/validate/AGENTS.md`.

**What fails today?**
In the eval run of 16 December, 1 of 160 model calls gave no usable result (case-10, run 2). The check used the rules for that call, so that case-run was wrong. The other 31 cases gave the same right answer in all 5 runs.

A quote that code refuses as checker talk gives `missing` ([ADR 0023](adr/0023-checker-talk-gives-missing.md)). The 65 case-runs with an injected order pass. Source: `eval/RESULTS.md`.

## Tech lead

**Why not let the model decide?**
A model can be wrong and cannot prove its answer. Code decides each fact, and the model only gives a status and an exact quote. Code checks the quote. Source: ADR 0001.

**How does it fit the EHR?**
The electronic health record (EHR) calls the service when the GP signs. The service reads FHIR R4 with the token of the GP. The sign hook is an assumption. Source: `docs/architecture.md`, "Integration".

**What about HL7 v2?**
Labs in HL7 v2 go through the integration engine and arrive as FHIR Observation. The service reads FHIR only. The API refuses HL7 v2 text with code 415. Source: `docs/architecture.md`, `src/api/AGENTS.md`.

**How big is each change?**
At most 300 production lines and one requirement. `make slice-check` measures it. Source: `AGENTS.md`, hard rule 8.

**What is not built?**
A sign-on, access control and a rate limit. The API has basic authentication and an optional TLS pair only. It is for local tests only. Source: `src/api/TODO.md`.
