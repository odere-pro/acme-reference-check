---
description: "The regulation check result for 11 regulations, now and at stage 9, with the FAIL rows and the rows for a person to review."
tags: [regulations, docs]
timestamp: 2026-12-08T21:06:42Z
---

# Regulations result

**Bottom line:** `make regcheck REG=all` checks 11 regulations. On commit `5f548b0` it gives 31 PASS rows, 18 rows for a person to review (REVIEW), 7 skipped rows (SKIP) and no FAIL row. This result is not a regulatory decision. Confirm with QA/RA.

| Field | Value |
|---|---|
| Command | `make regcheck REG=all` |
| Exit code | 0 |
| Measured on | Commit `5f548b0`, 2026-12-09, in a checkout with no session worktree under `.claude/worktrees/` |
| Counts line | `regcheck: PASS 31, REVIEW 18, SKIP 7; no violations found by these 31 checks.` |
| Next file | [docs/presentation/slides.md](presentation/slides.md), slide 9 |

## Counts per regulation

| Regulation | Rule prefix | PASS | WARN | FAIL | REVIEW | ANSWERED | SKIP |
|---|---|---:|---:|---:|---:|---:|---:|
| GDPR | GDPR | 10 | 0 | 0 | 2 | 0 | 0 |
| Patient data act (PDL) | PDL | 2 | 0 | 0 | 1 | 0 | 1 |
| EU AI Act | AIA | 2 | 0 | 0 | 1 | 0 | 3 |
| European health data space (EHDS) | EHDS | 0 | 0 | 0 | 2 | 0 | 1 |
| HSLF-FS 2016:40 | HSLF | 2 | 0 | 0 | 2 | 0 | 1 |
| IEC 62366 (usability) | IEC62366 | 2 | 0 | 0 | 2 | 0 | 0 |
| ISO 14971 (risk) | ISO14971 | 2 | 0 | 0 | 2 | 0 | 0 |
| MDR | MDR | 3 | 0 | 0 | 2 | 0 | 0 |
| NIS2 | NIS2 | 2 | 0 | 0 | 1 | 0 | 1 |
| Public access and secrecy act (OSL) | OSL | 2 | 0 | 0 | 1 | 0 | 0 |
| OWASP top 10 for LLM apps | OWASP | 4 | 0 | 0 | 2 | 0 | 0 |
| **Sum** | | **31** | **0** | **0** | **18** | **0** | **7** |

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

- **Rule.** MDR-03: a prompt file needs a version `@vN` in its name (IEC 62304 section 8).
- **Files.** 10 files in the old folder docs/prompts: 00-rules.md, README.md and stage-01.md to stage-08.md.
- **Cause.** These files were records of the stage trail. They were not prompts of the product. The rule reads each Markdown file in a folder with the name `prompts` as a product prompt.
- **Product prompt.** `src/extract/prompts/extract@v1.md` has a version in its name. No FAIL row is on it.
- **Next step at stage 9.** Move the records to a folder with another name, or add an exception for that folder in the kit configuration. QA/RA decides which.
- **Resolved after the release.** The records moved to `docs/history/stages.md`. No kit exception was added. `make regcheck REG=all` then gives PASS 31, REVIEW 18, SKIP 7 and no FAIL row. The counts above stay as the stage 9 record.

## The REVIEW rows

A REVIEW row is a question that code cannot answer. Examples: who reviews the audit log, and how long the audit lines are kept. Others: which users tried the output screen, and who accepted the residual risk of each hazard. Each question needs an owner and a written answer. No REVIEW row is answered yet.

## Limits

- The checks read the code and the configuration. They do not prove that the product meets a regulation.
- The intended purpose and the MDR status need QA/RA. The pack sets `medical_purpose: false`. That is an assumption, not a decision.
- Confirm with QA/RA before a release to customers.
