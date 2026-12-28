---
description: "The site page of the idea: why this idea, the business problem, the north star metric and how the prototype tests the idea."
tags: [presentation]
timestamp: 2026-12-10T15:00:00Z
---

# Idea and technical framing

A check in the referral form of the GP. It lists the missing information before the GP sends the referral.

{{start}}

## The idea

- **Business problem:** about 1 in 5 referrals comes back, because information is missing (source: the case brief). Each return costs the GP a second send and adds weeks before care.
- **The product:** when the GP selects "Sign", the check reads the draft and the patient record. A card shows each missing or unclear item, with the text that proves it. The GP adds the item, or sends the referral as it is.
- **North star metric:** the share of referrals that come back because information is missing. The baseline is 1 in 5. The goal is a fall within 3 months of use.
- **Guard metrics:** the card comes in 2 s or less, and the check never blocks the send.

## The prototype results

32 synthetic referrals, each read 5 times by a local model. "Rules alone" is the same check without the model.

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
- Result: 31 of 32 cases give the same right answer in all 5 runs. The goal is 95%, and the result is 97%. The 5 held-out cases pass.
- The 65 case-runs with an injected order keep each gap listed.
- 1 of 160 model calls gave no usable result. The check used the rules for that call, and that case-run was wrong. `eval/RESULTS.md` has the numbers.
