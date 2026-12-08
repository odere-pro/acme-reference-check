---
description: "The map of the regulations that apply to the referral check, with the reason for each."
tags: [regulations, spec]
timestamp: 2026-12-08T15:14:39Z
---

# Regulation map: referral check

**Bottom line:** GDPR, PDL and the EU AI Act apply directly to the referral check. The MDR is a scope guard: the check stays outside the MDR while it only lists missing elements. EHDS and NIS2 apply in a limited or indirect way. Each row below gives a reason, a design answer, a prototype proof and the source row. This is not legal advice. Confirm with QA/RA.

| Field | Value |
|---|---|
| Input | [02-compiled-spec.md](02-compiled-spec.md); from the input pack: `regulations/08-regulation-map.md`, `regulations/regulations.yaml`, `regulations/regulation-profile.yaml`, `regulations/red-lines.yaml` |
| Machine files | [regulations.yaml](regulations.yaml) (the kit router reads it), [regulation-profile.yaml](regulation-profile.yaml) |
| Source of each row | The row of `08-regulation-map.md` in the input pack, by its "Rule" cell |
| Dates | The pack checked the dates on 2026-12-02 from secondary sources. Confirm with the Official Journal before a pilot |
| Next stage | Stage 4 runs the kit router on `spec/regulations.yaml` and checks the expected result below |

## 1. Expected router result

| Regulation | Level in `regulations.yaml` | Expected router result |
|---|---|---|
| `gdpr` | direct | Applies |
| `pdl` | direct | Applies |
| `ai-act` | direct | Applies |
| `mdr` | scope-guard | Scope guard: applies only if the purpose changes |
| `ehds` | indirect | Limited or indirect |
| `nis2` | indirect | Limited or indirect |

## 2. Map

Legend for "Applies": `●` applies directly, `◐` applies, limited or indirect, `○` does not apply now, `!` applies only if the scope changes. The value is the "Referral" column of the source row.

| Regulation | Status | Applies | Why | Design answer | Prototype proof | Source row (`08-regulation-map.md`) |
|---|---|:-:|---|---|---|---|
| `gdpr` GDPR Art 5, 6, 9 | In force | ● | Referral text and record data are health data (Art 9) | Mask personal data before the model. One purpose per flow (R-M4) | A test shows that planted personal data never gets to the model | "GDPR Art 5, 6, 9 (basis, purpose, minimum; health data)" |
| `gdpr` GDPR Art 22 | In force | ● | The tool must not make an automated decision about the patient | The GP decides. "Send anyway" always works. The check never blocks (R-M9) | The check never blocks. The page has a dismiss button (R-S1, `cut` tag) | "GDPR Art 22 (automated decisions)" |
| `gdpr` GDPR Art 25, 32 | In force | ● | Data protection by design and security of the processing | Local model by default, or the AI Gateway. Least data. Encrypted transport | A loopback-only guard on the local route. No text in logs (R-M10) | "GDPR Art 25, 32 (by design, security)" |
| `gdpr` GDPR Art 28 | In force | ● | Acme is a processor for the region. The gateway and the model provider process data | Gateway and model provider under a DPA. Data stays in the EU | The gateway port. The config refuses cloud model names for real data | "GDPR Art 28 (processor contract)" |
| `gdpr` GDPR Art 35 | Before real data | ● | Health data at scale needs a DPIA | Do a DPIA before a pilot with real data | The DPIA is a named release gate | "GDPR Art 35 (DPIA)" |
| `pdl` PDL 2008:355 | In force | ● | The check reads patient records in care. Access must follow the care relationship and be logged | Read as the user, never wider. Log each read (R-M10) | One audit line per check: user and a hash of the patient reference | "PDL 2008:355 (care relationship, access log)" |
| `hslf-fs` HSLF-FS 2016:40 | In force | ● | The region must follow up access to patient data | Audit lines with fixed fields that the region can follow up (R-M10) | Audit JSONL with fixed fields | "HSLF-FS 2016:40 (log follow-up)" |
| `osl` OSL (secrecy) | In force | ● | Prompts and logs hold confidential patient data | Mask before the model. No content in logs or traces (R-M4, R-M10) | `include_content=False` on traces | "OSL (secrecy, public care)" |
| `mdr` MDR 2017/745, Rule 11 | In force | ! | An administrative purpose keeps the check outside Rule 11. A suggestion of a test or a diagnosis makes it a device | Keep the intended purpose administrative. No output suggests a diagnosis, a test, urgency or a treatment (R-M8) | The intended purpose is in the README | "MDR 2017/745, Rule 11" |
| `ai-act` EU AI Act Art 4 | Since 2 Feb 2025 | ● | AI output goes to clinicians. Users must know the limits | Train the users. Tell what the tool cannot do | An "AI draft - verify" label and a limits page | "EU AI Act Art 4 (AI literacy)" |
| `ai-act` EU AI Act Art 50 | From 2 Aug 2026 | ◐ | Users must know when content comes from AI | Mark each model finding (R-M8) | Each AI finding has `source: ai` and the versions | "EU AI Act Art 50 (transparency)" |
| `ai-act` EU AI Act high-risk, Annex I | 2 Aug 2028 (Reg. 2026/1744) | ! | Applies only if the check becomes a device | Risk management, logging, human oversight and accuracy, if the scope grows | Eval, audit lines and the human decision are ready (R-M10, R-M11) | "EU AI Act high-risk, Annex I (device AI)" |
| `ai-act` EU AI Act high-risk, Annex III | 2 Dec 2027 | ○ | The referral check is not in Annex III | No design answer is necessary now | – | "EU AI Act high-risk, Annex III" |
| `ehds` EHDS Reg. 2025/327 | In force; EHR duties from 2029 and 2031 | ◐ | The check runs inside an EHR system | Do not break EHR logging and interoperability (R-M1, R-M10) | FHIR bundle in. Audit line in AuditEvent shape out | "EHDS Reg. 2025/327 (EHR systems)" |
| `nis2` NIS2 / Cybersäkerhetslagen 2025:1506 | In force since 15 Jan 2026 | ◐ | Acme supplies healthcare providers. Supplier risk and incident reports apply | The model down or slow gives a rules-only result (R-M9). The referral check is not an incident signal | A fake time-out gives a result with `degraded: true` | "NIS2 / Cybersäkerhetslagen 2025:1506" |
| `iec-62304` IEC 62304 | Standard | ! | Applies only if the check becomes a device. The LLM is SOUP | Version the prompts and the models. Pin the model per run | Prompt files `@vN`. `models.yaml` pins the model | "IEC 62304 (device software lifecycle)" |
| `iso-14971` ISO 14971 | Standard | ◐ | No medical purpose. A hazard list is still good practice | Hazard, control and test for each hazard (section 4) | A hazard table with a test for each control | "ISO 14971 (risk)" |
| `iec-62366` IEC 62366-1 | Standard | ● | The users are clinicians. Automation bias is a use error | Show the evidence. "No findings" is not "approved". The GP decides (R-M8) | The output shows the evidence for each finding | "IEC 62366-1 (usability)" |
| `owasp-llm` OWASP LLM Top 10 | Practice | ● | A model reads untrusted referral text | Untrusted text. No tools. Checked output (R-M5, R-M6, R-M12) | Injection cases in the eval | "OWASP LLM Top 10" |

`iec-62304` is not in `regulations.yaml`, because it applies only if the scope changes.

## 3. Musts that answer the rules

| ID | Must | Regulations |
|---|---|---|
| R-M1 | Read a synthetic FHIR R4 bundle | `ehds` |
| R-M4 | Mask personal data before the model | `gdpr`, `osl` |
| R-M5 | Model status and exact quote per element | `owasp-llm` |
| R-M6 | A quote not in the text becomes `unclear` | `owasp-llm` |
| R-M8 | Output with source and versions | `ai-act`, `mdr`, `iec-62366`, `iso-14971` |
| R-M9 | Rules-only result when the model is down or slow | `gdpr`, `nis2`, `iso-14971` |
| R-M10 | One audit line per check, no free text | `gdpr`, `pdl`, `hslf-fs`, `osl`, `ai-act`, `ehds` |
| R-M11 | `make eval` with a rules-only baseline | `ai-act` |
| R-M12 | Injection text cannot mark a referral complete | `owasp-llm` |
| R-S1 | Web page with dismiss and send anyway (`cut` tag) | `iec-62366` |

## 4. Hazards (ISO 14971 style)

| Hazard | Control | Test |
|---|---|---|
| A missed gap: the referral comes back and care is late | Recall target. Rules for structured data | Eval recall per element (R-M11) |
| A false alarm: the GP ignores the tool | False-alarm target. Few findings | Eval false alarms per complete referral (R-M11) |
| Invented evidence | The quote must be in the text (R-M6) | Unit test, and eval quote validity before and after |
| Injected text marks the referral complete | Rules decide, not the model (R-M12) | Injection cases in the eval |

## 5. Red lines

The red lines come from `regulations/red-lines.yaml` in the input pack. The pack gives paths that do not exist in this repo. The paths of this build come in the system design of stage 5. `[Assumption]`

| Line | Regulation | Rule | Proof in the pack |
|---|---|---|---|
| CL-1 | GDPR Art 5, 9 | Text gets to a model only after `mask()`. The gateway refuses unmasked text | `make regcheck REG=gdpr` |
| CL-2 | GDPR, PDL | An audit line holds IDs, codes, counts, hashes, versions and timings only. No free text | Audit test |
| CL-3 | GDPR Art 22 | The GP decides. The tool never blocks the send and never sends by itself | CLI test |
| CL-4 | AI Act Art 50 | Each model finding shows source `ai` and the versions of the rules, the prompt and the model | Output test |
| CL-5 | MDR Rule 11 | No output, prompt or doc suggests a diagnosis, a test, urgency or a treatment | `make regcheck REG=mdr` |
| CL-6 | NIS2, GDPR | The model down or slow gives a rules-only result with `degraded: true` | Degraded test |
| CL-7 | GDPR | Only synthetic data. Text with personal data shape only in `data/synthetic` and in the fixtures folders of the features | `make pii-scan` |
| CL-8 | AI Act Art 15 | Injected text cannot change a finding or mark a referral complete | Injection test |
| CL-9 | All | A model or route change in `models.yaml` keeps the data-heritage fields and needs a new eval run | `make regcheck REG=ai-act` |

## 6. What the checks can say

The checks of this build can say only this: "no violations found by these N checks". Each check covers one rule. A pass is not a legal approval. Confirm with QA/RA.
