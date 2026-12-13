---
description: "Questions that an engineering manager, a product manager, a tech lead, an AI engineer and a GP can ask, with short answers and sources."
tags: [docs, presentation]
timestamp: 2026-12-10T13:00:00Z
---

# Questions and answers

**Bottom line:** each answer is short and names its source file. A number in an answer comes from that file. Where the answer is not known, the answer says so.

## Engineering manager (EM)

**How long did the build take?**
The timed build took 2h 57min of active time, in a box of 3h. Before it, the kit plugins and the evals of their skills took at least 13 min, out of the scope. Source: `docs/history/hours.md`.

**Can the team keep this up without the author?**
Yes, for the rules: `make check` enforces them, and each folder has an `AGENTS.md`. No, for the reviews: no PR has a review by a person yet. Source: `docs/guardrails.md`.

**What does it cost to run?**
On the local model the cost of a call is 0 dollars (USD). The token counts are not measured. A cloud model adds a cost for each call. Source: `docs/architecture.md`, NFR table.

**What is the largest risk to the team?**
Code that nobody understands goes to production. The answer is small PRs, a person who reviews each PR, and an author who can explain each line. Source: `docs/guardrails.md`.

**How do you know the practices work?**
Each team situation has a "worked if" signal with a baseline and a review date. Source: `docs/guardrails.md`, "How we know the practices work".

## Product manager (PM)

**Which problem does it solve?**
About 1 in 5 referrals comes back because information is missing **[Brief]**. The check shows the gaps before the GP sends the referral. Source: `docs/framing.md`.

**Who is the user?**
The general practitioner (GP), immediately before the send. Source: `spec/02-compiled-spec.md`.

**How do we measure success?**
The proposal: the share of referrals that the clinic sends back. The repo does not measure it yet, and the owner must accept the metric. Source: `docs/framing.md`.

**Does it block the GP?**
No. When the model is down or slow, the GP gets the rules-only result. The GP can always send. Source: architecture decision record (ADR) 0002, `docs/architecture.md`.

**Is it a medical device?**
Not known. The pack sets no medical purpose, but that is an assumption. The quality and regulatory team (QA/RA) decides before a release. Source: `docs/regulations-result.md`.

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
Login, access control, TLS and a rate limit. The API is for local tests only. Source: `src/api/TODO.md`.

## AI engineer

**Which model, and why?**
`gemma4:e4b-mlx` on the local Ollama, by default. It passed each threshold, costs USD 0 and keeps the data on the machine. On request, a run can use 1 of 3 OpenRouter models that passed the eval, on synthetic data only. When that model fails, the local model answers. Source: `spec/04-models.md`, `models.yaml`, ADR 0007.

**How do you evaluate a model that is not deterministic?**
20 labelled cases, 5 runs each, a rules-only baseline and 5 held-out cases. `pass_k` needs each run of a case to pass. The intervals are wide, and the page says so. Source: `eval/RESULTS.md`, `eval/evidence.md`.

**What about prompt injection?**
The referral text is data inside tags. Code refuses a quote from a sentence that speaks to the checker. The rules still list the gaps. Source: `src/validate/AGENTS.md`.

**What fails today?**
Case-20 in Swedish. The model reads the short form "ua" as "not done". It stays a FAIL on purpose. Source: `eval/evidence.md`.

**How do you change the model?**
Set `REFGAP_PROVIDER` and `REFGAP_MODEL`, or the CLI options `--provider` and `--model`. To add a model, edit `models.yaml` and run `make eval` again. An OpenRouter model needs an `eval` record with `result: pass`. No model name is in the code. Source: `docs/guide-models.md`, `src/config/AGENTS.md`.

## General practitioner (GP)

**Does the tool tell me what to do?**
No. It lists the elements that the referral does not have. It gives no diagnosis, test, urgency or treatment. You decide. Source: `README.md`, "Intended purpose".

**Can I trust a finding?**
Each finding shows its evidence: a quote from your text or a record reference. A finding from the model has the source `ai`. Source: `docs/usage.md`.

**What if the record and my text disagree?**
The finding is `conflict`. The record wins for facts, and you decide which fact is true. Source: `docs/usage.md`.

**Does it slow me down?**
The target is a result in 2 s or less at the 95th percentile (p95) on a warm model. On 2026-12-13 the warm local call took 1.8 s at p95. The model step has a hard limit of 10 s. After the limit you get the rules-only result, and you can always send. Source: ADR 0002, `eval/RESULTS.md`.

**Does my patient data go to the cloud?**
Not in this prototype: the model runs on the local machine, and the mask removes personal data before the gateway. Source: `src/privacy/mask.py`, `models.yaml`.
