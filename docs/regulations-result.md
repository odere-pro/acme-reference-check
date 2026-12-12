---
description: "The regulation check result for 11 regulations, now and at stage 9, with the FAIL rows and the rows for a person to review."
tags: [regulations, docs]
timestamp: 2026-12-08T21:06:42Z
---

# Regulations result

**Bottom line:** `make regcheck REG=all` checks 11 regulations. With the complete answers file, it gives 31 PASS rows, 18 answered review rows (ANSWERED) and 7 skipped rows (SKIP). It gives no FAIL row. The scalable vector graphics (SVG) namespace host is in `allowed_hosts` as a namespace, not as a supplier. This result is not a regulatory decision. Confirm with QA/RA.

| Field | Value |
|---|---|
| Command | `make regcheck REG=all` |
| Exit code | 0 |
| Measured on | `make check` on 2026-12-10, after the namespace entry in `devkit.toml`, in a session worktree. The run checks only its own checkout |
| Counts line | `regcheck: ANSWERED 18, PASS 31, SKIP 7; no violations found by these 31 checks.` |
| Answers | [reg-review.md](reg-review.md) |
| Next file | [docs/presentation/slides.md](presentation/slides.md), slide 9 |

## Counts per regulation

| Regulation | Rule prefix | PASS | WARN | FAIL | REVIEW | ANSWERED | SKIP |
|---|---|---:|---:|---:|---:|---:|---:|
| GDPR | GDPR | 10 | 0 | 0 | 0 | 2 | 0 |
| Patient data act (PDL) | PDL | 2 | 0 | 0 | 0 | 1 | 1 |
| EU AI Act | AIA | 2 | 0 | 0 | 0 | 1 | 3 |
| European health data space (EHDS) | EHDS | 0 | 0 | 0 | 0 | 2 | 1 |
| HSLF-FS 2016:40 | HSLF | 2 | 0 | 0 | 0 | 2 | 1 |
| IEC 62366 (usability) | IEC62366 | 2 | 0 | 0 | 0 | 2 | 0 |
| ISO 14971 (risk) | ISO14971 | 2 | 0 | 0 | 0 | 2 | 0 |
| MDR | MDR | 3 | 0 | 0 | 0 | 2 | 0 |
| NIS2 | NIS2 | 2 | 0 | 0 | 0 | 1 | 1 |
| Public access and secrecy act (OSL) | OSL | 2 | 0 | 0 | 0 | 1 | 0 |
| OWASP top 10 for LLM apps | OWASP | 4 | 0 | 0 | 0 | 2 | 0 |
| **Sum** | | **31** | **0** | **0** | **0** | **18** | **7** |

## The W3C host in `allowed_hosts`

On 10 Dec 2026, `GDPR-06`, `NIS2-03` and `AIA-05` gave FAIL on one line: `scripts/diagrams.py:14`, the `NS` string with the SVG namespace of the W3C.

- Each diagram file must declare this namespace. The code never calls its host.
- The host rule of the kit flags each URL text in a `.py` file. The kit has no exemption for one line.
- `devkit.toml` now lists `www.w3.org` in `allowed_hosts`. The entry is a namespace, not a supplier. No personal data and no model call goes to this host.
- The gateway does not read this list. The model hosts come from the routes in `models.yaml`.
- Next step: report the false positive to the kit owner. When the kit skips XML namespace strings, remove the entry.

On the same day, the site scripts also gave 10 `OSL-02` rows. The fix moved each variable out of the raise message.

## The 7 SKIP rows

The stage in `spec/regulations.yaml` is `scaffold`. At this stage the kit skips 7 rules:

| Rule | Why the kit skips it |
|---|---|
| SKIP PDL-01 | Every patient read writes an AuditEvent: a rule for a later stage |
| SKIP AIA-01 | Findings carry `source='ai'`: a rule for a later stage |
| SKIP AIA-03 | Eval thresholds once the build starts: a rule for a later stage |
| SKIP AIA-04 | Each AI use writes an AuditEvent: a rule for a later stage |
| SKIP EHDS-01 | Read FHIR with `fhir.resources`: a rule for a later stage |
| SKIP NIS2-01 | A degraded path exists: a rule for a later stage |
| SKIP HSLF-02 | The audit call sits in a `finally` block: the kit finds no app code at this stage |

## Why the stage stays scaffold

`spec/regulations.yaml` keeps `stage: scaffold`. At stage `build`, the kit checks 2 more rules, and both give FAIL:

| Rule | Why it fails |
|---|---|
| PDL-01 | Each patient read must write an EHR AuditEvent. The prototype reads a synthetic file and writes its own audit line only |
| AIA-04 | Each AI use must write an AuditEvent. The prototype writes its own audit line, not an AuditEvent |

The target product closes both rows with the "Logging under PDL" row of the NFR table in [architecture.md](architecture.md). Until then, stage `build` is not true for this prototype. Command: set `stage: build` in a scratch copy and run `make regcheck REG=all`. It gives `regcheck: ANSWERED 18, FAIL 2, PASS 36; 2 violations found.`

## Session worktrees

A checkout that holds a session worktree under `.claude/worktrees/` gives 3 GDPR-10 FAIL rows, one for each import in the copy of `src/gateway/clients.py`. The rows are on the copy, not on the product code. Run the check in a checkout with no session worktree.

## The stage 9 record

At stage 9, the check gave 30 PASS rows and 10 FAIL rows. The table keeps that record.

| Regulation | Rule prefix | PASS | WARN | FAIL | REVIEW | ANSWERED | SKIP |
|---|---|---:|---:|---:|---:|---:|---:|
| GDPR | GDPR | 10 | 0 | 0 | 2 | 0 | 0 |
| Patient data act (PDL) | PDL | 2 | 0 | 0 | 1 | 0 | 1 |
| EU AI Act | AIA | 2 | 0 | 0 | 1 | 0 | 3 |
| European health data space (EHDS) | EHDS | 0 | 0 | 0 | 2 | 0 | 1 |
| HSLF-FS 2016:40 | HSLF | 2 | 0 | 0 | 2 | 0 | 1 |
| IEC 62366 (usability) | IEC62366 | 2 | 0 | 0 | 2 | 0 | 0 |
| ISO 14971 (risk) | ISO14971 | 2 | 0 | 0 | 2 | 0 | 0 |
| MDR | MDR | 2 | 0 | 10 | 2 | 0 | 0 |
| NIS2 | NIS2 | 2 | 0 | 0 | 1 | 0 | 1 |
| Public access and secrecy act (OSL) | OSL | 2 | 0 | 0 | 1 | 0 | 0 |
| OWASP top 10 for LLM apps | OWASP | 4 | 0 | 0 | 2 | 0 | 0 |
| **Sum** | | **30** | **0** | **10** | **18** | **0** | **7** |

### The FAIL rows of stage 9

- **Rule.** MDR-03: a prompt file needs a version `@vN` in its name (International Electrotechnical Commission (IEC) 62304 section 8).
- **Files.** 10 files in the old folder docs/prompts: 00-rules.md, README.md and stage-01.md to stage-08.md.
- **Cause.** These files were records of the stage trail. They were not prompts of the product. The rule reads each Markdown file in a folder with the name `prompts` as a product prompt.
- **Product prompt.** `src/extract/prompts/extract@v1.md` has a version in its name. No FAIL row is on it.
- **Next step at stage 9.** Move the records to a folder with another name, or add an exception for that folder in the kit configuration. QA/RA decides which.
- **Resolved after the release.** The records moved to `docs/history/stages.md`. No kit exception was added. `make regcheck REG=all` then gave PASS 31, 18 rows for a person to review (REVIEW), SKIP 7 and no FAIL row. The counts above stay as the stage 9 record.

## The REVIEW rows

A REVIEW row is a question that code cannot answer. Examples: who reviews the audit log, and how long the audit lines are kept. Others: which users tried the output screen, and who accepted the residual risk of each hazard. Each question needs an owner and a written answer. [reg-review.md](reg-review.md) answers each of the 18 rows with cites. 9 answers say "Not decided. Gate before real data. Owner: QA/RA".

## Limits

- The checks read the code and the configuration. They do not prove that the product meets a regulation.
- The intended purpose and the MDR status need QA/RA. The pack sets `medical_purpose: false`. That is an assumption, not a decision.
- Confirm with QA/RA before a release to customers.
