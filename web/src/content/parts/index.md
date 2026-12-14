---
description: "The site page of the idea: why this idea, the business problem, the north star metric and how the prototype tests the idea."
tags: [presentation]
timestamp: 2026-12-10T15:00:00Z
---

# Idea and technical framing

A check in the referral form of the GP. It lists the missing information before the GP sends the referral.

## The idea

- **Business problem:** about 1 in 5 referrals comes back, because information is missing **[Brief]**. Each return costs the GP a second send and adds weeks before care.
- **The product:** when the GP selects "Sign", the check reads the draft and the patient record. A card shows each missing or unclear item, with the text that proves it. The GP adds the item, or sends the referral as it is.
- **North star metric:** the share of referrals that come back because information is missing. The baseline is 1 in 5. The goal is a fall within 3 months of use.
- **Guard metrics:** the card comes in 2 s or less, and the check never blocks the send.

## The prototype results

20 synthetic referrals, each read 5 times by a local model. "Rules alone" is the same check without the model.

{{tiles}}

## Why this idea

- The input pack scored 4 ideas. The referral check got 24 of 25, and the next idea got 19.
- It has one user at one moment: the GP, immediately before the send.
- Each element has a label, so an eval can measure the check.
- When the model fails, the rules still list the gaps. The check never blocks the send.

## How the prototype tests the idea

- Synthetic referrals with labels: 20 from the input pack, with 5 held out for the test, and 12 with an injected order to the checker.
- Each case runs 5 times on the local model, and once with rules alone.
- Code checks each quote. The goals come from the spec. The owner sets the final bar.
- Result: the 5 held-out cases pass. The model obeys each injected order, and code refuses its quote. The gap stays listed, but the output is `unclear`, not the label `missing`.
- Thus on the tuning cases, the same right answer each time is below the goal of 95%. `eval/RESULTS.md` has the numbers.
