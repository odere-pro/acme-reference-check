---
description: "Part 1 of the presentation: the idea, the core technical problem and the riskiest assumption, with the test of the prototype."
tags: [presentation, docs]
timestamp: 2026-12-10T12:00:00Z
---

# Idea and technical framing

**Bottom line:** the referral check lists the elements that a draft GP referral does not have, before the GP sends it. The hard part is to read free text and tell "not written" from "stated absent". The riskiest assumption is that a local model can do this with quotes that code can check. The eval of 20 synthetic cases tests it.

## Which idea and why

The input pack scored 4 ideas of the backlog. The referral check got 29 of 30, and the next ideas got 22 (`spec/02-compiled-spec.md`).

- **A real problem.** About 1 in 5 referrals comes back because information is missing **[Brief]**. Each return adds weeks before care.
- **One user at one moment.** The GP, immediately before the send.
- **An objective eval.** Each element has a label, so a number can show if the check works.
- **A safe fallback.** When the model fails, the rules still list the gaps. The check never blocks the send.
- **The real integration path.** It reads FHIR R4 and calls the model only through the AI Gateway.

## The core technical problem

A referral is free text in Swedish or English. The check must give one status for each element of the checklist.

| Text in the referral | Status |
|---|---|
| "Current medication: none" | `stated_absent` |
| No word about medication | `missing` |
| "On the usual tablets" | `unclear` |
| "No regular medication", but the record has an active medicine | `conflict` |

Plain code cannot read this language. A model can, but a model can be wrong and cannot prove its answer. Thus the model only gives a status and an exact quote. Code checks that the quote is in the text, and code decides each fact from the record (architecture decision record (ADR) [0001](adr/0001-rules-decide-model-extracts.md)).

## The riskiest assumption

**The model can tell `stated_absent`, `missing` and `unclear` apart in GP text, with a quote that is in the text.** If this is false, the check gives false alarms, and the GP stops trusting it.

## How the prototype tests it

1. 20 synthetic referrals with labels: complete, missing, negation, implied, record only, conflict, old lab, injection and language.
2. Each case runs 5 times on the local model, against a rules-only baseline. 5 cases are held out.
3. Code checks each quote. The thresholds in `eval/thresholds.yaml` decide PASS or FAIL.
4. A failed number stays a FAIL. The Swedish case-20 still fails, and the result says so.

The table below comes from `eval/RESULTS.md`. Part 8 of the site, "Data set explorer", shows each case.
