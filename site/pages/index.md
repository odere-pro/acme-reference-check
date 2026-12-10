---
description: "The site page of the idea: why this idea, the core problem, the riskiest assumption and how the prototype tests it."
tags: [presentation]
timestamp: 2026-12-10T15:00:00Z
---

# Idea and technical framing

A check in the referral form of the GP. It lists the missing information before the GP sends the referral.

## The idea

1. The GP writes a draft referral and selects "Sign".
2. The check reads the draft and the patient record.
3. A card shows each missing or unclear item, with the text that proves it.
4. The GP adds the item, or sends the referral as it is.

## What the GP gets

- Fewer referrals sent back. The patient does not wait weeks for a second send.
- Each item points to the text or the record value behind it. The GP does not search.
- The card comes in about 2 s, inside the normal sign step.
- The GP decides. The check never blocks the send.

## The prototype results

20 synthetic referrals, each read 5 times by a local model. "Rules alone" is the same check without the model.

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

- 20 synthetic referrals with labels: 15 to tune the prompt, 5 held out for the test.
- Each case runs 5 times on the local model, and once with rules alone.
- Code checks each quote. The goals come from the spec. The owner sets the final bar.
- Result: each goal passes. One case is still wrong: case-20, in Swedish. The model reads the short form for "electrocardiogram (EKG) with no remarks" as "not done".
- Thus on the 15 tuning cases, the same right answer each time is 93%, below the goal of 95%.

## Read more

- [The decision: rules decide, the model only extracts](../../docs/adr/0001-rules-decide-model-extracts.md)
- [The eval results](../../eval/RESULTS.md)
- [The compiled spec and the idea scores](../../spec/02-compiled-spec.md)
