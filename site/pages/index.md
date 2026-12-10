---
description: "The site page of the idea: why this idea, the core problem, the riskiest assumption and how the prototype tests it."
tags: [presentation]
timestamp: 2026-12-10T15:00:00Z
---

# Idea and technical framing

The check lists what a draft GP referral misses, before the GP sends it.

{{tiles}}

## Why this idea

- About 1 in 5 referrals comes back, because information is missing **[Brief]**. Each return adds weeks before care.
- It has one user at one moment: the GP, immediately before the send.
- Each element has a label, so an eval can measure the check.
- When the model fails, the rules still list the gaps. The check never blocks the send.

## The core problem

The check must tell "not written" from "stated absent" in free text.

| Text in the referral | Status |
|---|---|
| "Current medication: none" | `stated_absent` |
| No word about medication | `missing` |
| "On the usual tablets" | `unclear` |
| "No regular medication", but the record has an active medicine | `conflict` |

{{legend}}

- A model can read this text, but it can be wrong and it cannot prove its answer.
- Thus the model gives only a status and an exact quote.
- Code checks the quote and decides each fact from the record.

## The riskiest assumption

A local model can tell `stated_absent`, `missing` and `unclear` apart, with a quote that is in the text.

## How the prototype tests it

- 20 synthetic referrals with labels, 5 runs each, against a rules-only baseline.
- Code checks each quote. The thresholds of the owner decide PASS or FAIL.
- A failed number stays a FAIL. The Swedish case-20 still fails.

## Read more

- [The decision: rules decide, the model only extracts](../../docs/adr/0001-rules-decide-model-extracts.md)
- [The eval results](../../eval/RESULTS.md)
- [The compiled spec and the idea scores](../../spec/02-compiled-spec.md)
