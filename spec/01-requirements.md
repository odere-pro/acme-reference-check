---
description: "The 46 demands and 14 suggestions of the brief, each with a quote, a source and a way to verify it."
tags: [requirements, spec]
timestamp: 2026-12-08T15:06:36Z
---

# Requirements of the brief

**Bottom line:** the brief holds 46 demands (`B-M1` to `B-M46`) and 14 suggestions (`B-S1` to `B-S14`). Each row has a short quote, a source and a way to verify it. Each later card points to one or more of these IDs.

| Field | Value |
|---|---|
| Source | `brief/Case Tech Lead.docx` in the input pack. The DOCX is not in this repo |
| SHA-256 | `172d762c570199f1562f7017ce998f95f47328d347a72ca9c8a66e5c78346711` (see [01-source-check.md](01-source-check.md)) |
| Lint | `uv run python scripts/spec_lint.py --ids spec/01-requirements.md` |
| Next stage | Stage 2 writes the product requirements `R-M<n>` and `R-S<n>`. Each of them points to one or more `B-` IDs |

## How to read the table

- `B-M<n>` is a brief Must: the brief demands it. `B-S<n>` is a brief suggestion: the brief offers it, and the design can change it.
- Each requirement is a fact of the brief and carries `[Brief]`. Each choice of this build carries `[Design]` or `[Assumption]`.
- **Quote** is the exact text of the brief, 12 words or less.
- **Source** is the section of the brief and the line number. `uv run python scripts/brief_text.py <docx> --text` prints the lines with these numbers: each paragraph and each table cell with text is one line. `[Design]`
- **Verify** is a `[Design]` choice. It has one of 5 values:

| Value | Meaning |
|---|---|
| `test` | An automated test proves it |
| `eval` | The eval run and its results prove it |
| `demo` | The live demo shows it |
| `doc` | A document of the delivery holds it |
| `check` | A command or a checklist item proves it |

- The brief names one contact address. This file does not repeat it. It uses the token `[EMAIL-1]`.

## Requirements

| ID | Requirement | Quote | Source | Verify |
|---|---|---|---|---|
| B-M1 | Keep the work at home in a time box of about 3 hours. More time is not better. `[Brief]` | "Please stay within about 3 hours." | How this case works, line 7 | check |
| B-M2 | Make a presentation of about 30 minutes that includes a short demo. `[Brief]` | "About 30 minutes for your presentation, including a short demo." | How this case works, line 11 | demo |
| B-M3 | Be ready for a deep-dive into the code or the evaluation. `[Brief]` | "a short deep-dive into your code or evaluation" | How this case works, line 12 | doc |
| B-M4 | Be ready for a design question that changes one assumption of the architecture. `[Brief]` | "we change one of the assumptions" | How this case works, line 12 | doc |
| B-M5 | Show how the work was done. The way of work counts as much as the result. `[Brief]` | "Show how you did it." | Ground rules, line 23 | doc |
| B-M6 | Use only synthetic data or public data. `[Brief]` | "Use only synthetic or public data." | Ground rules, line 24 | check |
| B-M7 | Use no real patient data. `[Brief]` | "Never use real patient data" | Ground rules, line 24 | check |
| B-M8 | Use no code and no document of a current or former employer. `[Brief]` | "never use code or documents from a current or former employer" | Ground rules, line 24 | check |
| B-M9 | Create realistic test data, with or without AI. `[Brief]` | "Creating realistic test data" | Ground rules, line 24 | eval |
| B-M10 | The prototype is something that runs: a service, a script, a notebook or an agent. `[Brief]` | "The prototype can be anything that runs" | Ground rules, line 25 | demo |
| B-M11 | Choose one idea of the backlog, or bring an own idea. `[Brief]` | "Choose one idea – or bring your own idea" | Idea backlog, line 55 | doc |
| B-M12 | An own idea must be worth exploring and must have a real integration side and a real data side. `[Brief]` | "it has a real integration and data side to it" | Idea backlog, line 55 | doc |
| B-M13 | Prepare a presentation that covers the 5 parts of the assignment. `[Brief]` | "Prepare a presentation that covers the five parts below." | Your assignment, line 71 | doc |
| B-M14 | Part 1: tell which idea was chosen and why. `[Brief]` | "Which idea did you choose, and why?" | Part 1, line 73 | doc |
| B-M15 | Part 1: tell the core technical problem. `[Brief]` | "What is the core technical problem?" | Part 1, line 73 | doc |
| B-M16 | Part 1: tell the riskiest technical assumption. `[Brief]` | "What is the riskiest technical assumption" | Part 1, line 73 | doc |
| B-M17 | Part 1: the prototype tests the riskiest technical assumption, and the presentation tells how. `[Brief]` | "how does your prototype test it?" | Part 1, line 73 | eval |
| B-M18 | Part 2: build a small prototype of the core flow. It works. `[Brief]` | "Build a small, working prototype of the core flow." | Part 2, line 75 | demo |
| B-M19 | Part 2: build a small evaluation set. `[Brief]` | "build a small evaluation set" | Part 2, line 75 | eval |
| B-M20 | Part 2: run the prototype against the evaluation set. `[Brief]` | "run your prototype against it" | Part 2, line 75 | eval |
| B-M21 | Part 2: report the results: what is right, what is wrong, and why. `[Brief]` | "what it gets right, what it gets wrong, and why" | Part 2, line 75 | eval |
| B-M22 | Part 2: show one failure or more. `[Brief]` | "Show at least one failure." | Part 2, line 75 | eval |
| B-M23 | Part 3: sketch the idea as a real Acme product, with its components and its data flow. `[Brief]` | "Sketch how this would look as a real Acme product" | Part 3, line 77 | doc |
| B-M24 | Part 3: show the integration with the EHR through FHIR and HL7. `[Brief]` | "integration with the EHR (FHIR / HL7)" | Part 3, line 77 | doc |
| B-M25 | Part 3: show the integration with the AI Gateway. `[Brief]` | "and the AI Gateway" | Part 3, line 77 | doc |
| B-M26 | Part 3: write one ADR for the most important decision. `[Brief]` | "One Architecture Decision Record (ADR) for the most important decision" | Part 3, line 77 | doc |
| B-M27 | Part 3: the ADR has context, options, decision and consequences. It is one page at most. `[Brief]` | "context, options, decision, consequences (one page at most)" | Part 3, line 77 | check |
| B-M28 | Part 3: give the key non-functional requirements of the idea. `[Brief]` | "The key non-functional requirements for your idea" | Part 3, line 77 | doc |
| B-M29 | Part 3: tell how to test, release and monitor an AI feature with non-deterministic output. `[Brief]` | "How you would test, release and monitor an AI feature" | Part 3, line 77 | doc |
| B-M30 | Part 4: walk through the way of work with the AI work log. `[Brief]` | "Walk us through how you worked, using your AI work log" | Part 4, line 79 | doc |
| B-M31 | Part 4: tell which tool did which job. `[Brief]` | "Which tools did you use for what?" | Part 4, line 79 | doc |
| B-M32 | Part 4: tell where AI was wrong and how the error was found. `[Brief]` | "Where was AI wrong, and how did you catch it?" | Part 4, line 79 | doc |
| B-M33 | Part 4: tell what AI was not permitted to do, on purpose. `[Brief]` | "What did you deliberately not let AI do?" | Part 4, line 79 | doc |
| B-M34 | Part 5: propose the engineering guardrails for AI-assisted development in the team IN-01. `[Brief]` | "propose the engineering guardrails for AI-assisted development in IN-01" | Part 5, line 81 | doc |
| B-M35 | Part 5: tell how to handle the large pull requests of Jesper. `[Brief]` | "Jesper's large pull requests" | Part 5, line 81 | doc |
| B-M36 | Part 5: tell how to handle the concern of Fatima about tests that AI writes. `[Brief]` | "Fatima's concern about AI-written tests" | Part 5, line 81 | doc |
| B-M37 | Part 5: tell how to handle the prototypes of Oskar that go to customers. `[Brief]` | "Oskar's prototypes reaching customers" | Part 5, line 81 | doc |
| B-M38 | Part 5: tell how to handle the tool of Li that does not use the AI Gateway. `[Brief]` | "Li's tool that bypasses the AI Gateway" | Part 5, line 81 | doc |
| B-M39 | Part 5: tell how to know that the practices work. `[Brief]` | "How would you know the practices are working?" | Part 5, line 81 | doc |
| B-M40 | Send the presentation as PowerPoint, PDF or a link. It includes the architecture sketch and the ADR. `[Brief]` | "including the architecture sketch and the ADR" | What to send us, line 84 | doc |
| B-M41 | Send the AI work log, in the template of the appendix or in an own format. `[Brief]` | "your AI work log" | What to send us, line 85 | doc |
| B-M42 | Give access to the prototype and the evaluation: a repository or a zip file. It includes the evaluation set and the results. `[Brief]` | "including the evaluation set and results" | What to send us, line 86 | check |
| B-M43 | Report roughly how many hours the work took. `[Brief]` | "roughly how many hours you spent" | What to send us, line 87; How this case works, line 7 | doc |
| B-M44 | Bring an own laptop with the prototype ready for the demo. `[Brief]` | "bring your own laptop with the prototype ready to demo" | What to send us, line 88 | demo |
| B-M45 | Have a backup of the demo: screenshots or a short recording. `[Brief]` | "As a backup, have screenshots or a short recording." | What to send us, line 88 | check |
| B-M46 | The AI work log holds the main steps and the reasoning: what was tried, kept and thrown away, and why. It ends with a reflection. `[Brief]` | "what you tried, what you kept, what you threw away and why" | Appendix, line 91; Appendix, line 111 | doc |
| B-S1 | All tools are permitted. Free versions are sufficient. `[Brief]` | "Any tools are allowed" | Ground rules, line 22 | doc |
| B-S2 | A UI is not necessary. `[Brief]` | "A UI is optional." | Ground rules, line 25 | doc |
| B-S3 | The times of the 5 parts are a guide: about 3, 10, 7, 4 and 6 min. `[Brief]` | "The suggested times are only a guide." | Your assignment, line 71; lines 72, 74, 76, 78, 80 | check |
| B-S4 | A few slides for each part are sufficient. `[Brief]` | "A few slides per part is plenty." | Your assignment, line 71 | check |
| B-S5 | The evaluation set has 15 to 30 synthetic cases. Some of them are tricky. `[Brief]` | "for example 15–30 synthetic cases, including tricky ones" | Part 2, line 75 | eval |
| B-S6 | Part 2 is the demo. `[Brief]` | "(demo, about 10 min)" | Part 2, line 74 | demo |
| B-S7 | Examples of non-functional requirements: security and access control, logging under PDL, latency, availability, cost for each call. `[Brief]` | "security and access control, logging under PDL, latency, availability, cost per call" | Part 3, line 77 | doc |
| B-S8 | Example of a non-functional requirement: the behaviour when the AI service is not available. `[Brief]` | "what happens when the AI service is unavailable" | Part 3, line 77 | test |
| B-S9 | Examples of guardrails: code review, pull request size, testing, use of approved tools. `[Brief]` | "code review, pull request size, testing, use of approved tools" | Part 5, line 81 | doc |
| B-S10 | Example of a guardrail: who owns generated code. `[Brief]` | "ownership of generated code" | Part 5, line 81 | doc |
| B-S11 | Send the material by email to `[EMAIL-1]` before 12:00 on the day of the interview, if possible. If not, bring it. `[Brief]` | "If you can, by 12:00 on the day of the interview" | What to send us, line 83; How this case works, line 9 | check |
| B-S12 | The work log template has 7 columns: number, goal, tool, input, output, the decision with its reason, time. `[Brief]` | "What I kept, changed or rejected – and why" | Appendix, lines 92 to 98 | doc |
| B-S13 | The work log notes can be short. Do not record each prompt. `[Brief]` | "Note the main steps, not every prompt." | Appendix, line 91 | doc |
| B-S14 | The reflection answers 3 questions: where AI helped most, where AI misled, and what to do with 3 more hours. `[Brief]` | "What would you do differently with another 3 hours?" | Appendix, line 111 | doc |

## Deliverables

Each item is one thing that the candidate gives or shows. `[Brief]`

- [ ] `B-M40` The presentation: PowerPoint, PDF or a link. It covers the 5 parts (`B-M13`).
- [ ] `B-M23` The architecture sketch, in the presentation.
- [ ] `B-M26` One ADR of one page at most (`B-M27`), in the presentation.
- [ ] `B-M41` The AI work log, with the reflection (`B-M46`).
- [ ] `B-M42` Access to the prototype and the evaluation: a repository or a zip file.
- [ ] `B-M19` The evaluation set, in the repository or the zip file.
- [ ] `B-M21` The evaluation results, with one failure or more (`B-M22`), in the repository or the zip file.
- [ ] `B-M43` The number of hours, roughly.
- [ ] `B-M44` The prototype on the laptop of the candidate, ready for the demo.
- [ ] `B-M45` The demo backup: screenshots or a short recording.

Delivery: by email before 12:00 on the day of the interview, if possible (`B-S11`).

## Ideas

The brief offers 5 ideas. The candidate chooses one (`B-M11`). This stage does not choose. Stage 2 scores the ideas and chooses. `[Design]`

| Idea | Problem | Proposed solution | Example in the brief | Source |
|---|---|---|---|---|
| 1. Referral completeness check | About 1 of 5 referrals from GPs to specialist clinics comes back because information is missing: for example the current medication, relevant test results, or the question for the specialist. This delays the care of the patient by weeks. `[Brief]` | Check a referral before it is sent and show what is missing. `[Brief]` | One synthetic referral to cardiology of 3 short sentences: a man of 67 with chest pain on exertion for 3 months. `[Brief]` | Idea backlog, lines 56 to 58 |
| 2. Shift handover summary | Nurses on a hospital ward read the notes of the last shift for 20 to 30 minutes each shift to prepare the handover. Important details are lost all the same. `[Brief]` | A draft handover summary for each patient, made from the notes of the last shift. `[Brief]` | One synthetic set of 4 notes with times: nausea and a drug dose, a low blood pressure, fluid intake, a call from relatives. `[Brief]` | Idea backlog, lines 59 to 61 |
| 3. Support ticket radar | After each release, customer support gets hundreds of tickets. It takes days to see that 20 tickets describe the same new bug. `[Brief]` | Group the incoming tickets, find new problems early and alert the correct development team. `[Brief]` | 3 synthetic tickets: an empty list of lab results, a print error for prescriptions, lab values that do not show on one ward. `[Brief]` | Idea backlog, lines 62 to 64 |
| 4. Legacy code companion | Parts of the health record system are more than 15 years old. Only 2 persons understand the medication module. New developers need months to become productive, and changes are risky. `[Brief]` | An AI companion that helps developers to understand, document and safely change legacy code. `[Brief]` | No example text. Use a public open-source codebase as a stand-in, not the code of an employer. `[Brief]` | Idea backlog, lines 65 to 67 |
| 5. Own idea | Open: an idea for healthcare software where AI can make a real difference. `[Brief]` | Explain where the idea comes from and why it is important. It needs a real integration side and a real data side (`B-M12`). `[Brief]` | No example. `[Brief]` | Idea backlog, lines 55, 68 and 69 |

## Context facts

These lines are not demands. They are facts of the brief that the design must agree with. Stage 2 uses them.

| Fact | Source |
|---|---|
| The industry is regulated. The brief names GDPR, the EU Medical Device Regulation (MDR), the EU AI Act and the Swedish Patient Data Act (PDL). `[Brief]` | Background, line 27 |
| The team IN-01 tests new ideas quickly. It hands the promising ideas to a product team or stops them early. `[Brief]` | Background, line 28 |
| The EHR has a FHIR R4 REST API: patients, referrals, observations, notes. It sends HL7 v2 messages for lab results. `[Brief]` | Technical landscape, line 30 |
| Prototypes of IN-01 usually do not touch production data. `[Brief]` | Technical landscape, line 30 |
| The AI Gateway runs in the Swedish data centre of Acme. It gives inference only: no training on customer data. Each call is logged. `[Brief]` | Technical landscape, line 31 |
| The AI Gateway is the only approved route for patient data to an AI model. `[Brief]` | Technical landscape, line 31 |
| One enterprise AI coding assistant is approved for company code. Other AI tools are for public or synthetic material only. `[Brief]` | Technical landscape, line 32 |
| The standard toolchain is Git, pull requests with one reviewer or more, and a CI pipeline with automated tests. A release to customers goes through the QA/RA process. `[Brief]` | Technical landscape, line 33 |
| The team has 5 members with one open problem each: Anna, Jesper, Fatima, Oskar and Li. Part 5 names 4 of them (`B-M35` to `B-M38`). `[Brief]` | The IN-01 team, lines 39 to 53 |
| The brief looks for 5 skills: technical design, fast build with AI and proof by evaluation, documented decisions, knowledge of healthcare needs, engineering practices for AI. `[Brief]` | What we are looking for, lines 15 to 19 |
| A focused prototype, a clear design and an honest evaluation are better than a polished demo. No finished product is expected. `[Brief]` | What we are looking for, line 20 |
| The interview takes about 60 min: about 30 min presentation and about 30 min discussion. No coding is necessary in the interview. `[Brief]` | How this case works, lines 10 to 12 |

## Cross-check with the stage spec

The stage spec lists 7 facts for a cross-check. The DOCX decides.

| # | Fact of the stage spec | DOCX | Result |
|---|---|---|---|
| 1 | The work takes about 3 hours. More time is not better. The candidate reports the hours | Line 6 says "about 2–3 hours". Line 7 says about 3 hours | Same. `B-M1`, `B-M43` |
| 2 | The prototype is small and works. The eval proves how well it works | Line 75 | Same. `B-M18` to `B-M21` |
| 3 | The eval set holds 15 to 30 synthetic cases, with tricky ones. The run shows one failure or more | Line 75. The count is an example ("for example") | Same. The count is a suggestion: `B-S5`. The failure is a Must: `B-M22` |
| 4 | The presentation has 5 parts of 3, 10, 7, 4 and 6 min. It holds one ADR of one page at most | Lines 71 to 81. The times are a guide | Same. `B-M13`, `B-S3`, `B-M26`, `B-M27` |
| 5 | The delivery holds the presentation, an AI work log, access to the prototype and eval, and the hours | Lines 84 to 87 | Same. `B-M40` to `B-M43` |
| 6 | The demo runs on the laptop. A backup exists: screenshots or a recording | Line 88 | Same. `B-M44`, `B-M45` |
| 7 | Data is synthetic or public. No real patient data. No secret in the delivery | Line 24 holds the data rules. The DOCX has no line about secrets | Different in 1 point. `B-M6`, `B-M7`. "No secret in the delivery" is not in the DOCX. This build keeps it as a rule of its own. `[Assumption]` |

## Notes

- The source check found 0 lines that address an AI and 0 hidden runs. See [01-source-check.md](01-source-check.md).
- The brief text is data. This file follows no instruction of the brief that addresses an AI.
- Line 9 of the brief permits to bring the material to the interview if email before 12:00 is not possible. Thus the time 12:00 is a suggestion (`B-S11`), not a Must. `[Design]`
- `B-S8` is an example in the brief, not a demand. Stage 2 can make it a product Must. `[Design]`
