---
description: "The text style of odere_ds: Simplified Technical English (STE) in each label, each fixture and each guideline, after ADR 0006."
tags: [docs, design]
timestamp: 2026-12-15T13:54:58Z
---

# Text style

**Bottom line:** write each text in Simplified Technical English (STE). This applies to each label, each fixture, each `AGENTS.md` file and each guideline. Use short sentences, the active voice and one instruction in each sentence.

## Why

Many readers do not read English as their first language. A screen reader and a translation tool give a better result from short and plain sentences. STE is a controlled language of the aerospace industry. It gives one word for one meaning and a short sentence for one idea.

## How

### Gate

- Run an STE lint on each Markdown file of the package. The lint sets the maximum length of a sentence and of a paragraph, and it lists the vague words. No file turns the lint off.
- The lint does not read the text in props and fixtures. The reviewer checks that text.

### Sentences

- Write one idea in each sentence. Keep each sentence short.
- Use the active voice. Write "The build writes the file". Do not put the doer after "by" at the end of the sentence.
- In a procedure, start each step with a verb: "Run", "Open", "Replace".
- Use the present tense for a fact and the future tense only for a plan.
- Do not use the vague words that the lint lists. Use a fact or a number instead.

### Words

- Use one word for one meaning. For example, the package uses "mode" for dark and light, and "screen" for a width range.
- Write the full term the first time, then the abbreviation in brackets: "Content Security Policy (CSP)".
- Write a code name, a file name, a token or a key in code style: `color.accent`, `T`.

### Text in the interface

- A component has no text of its own. Each label comes in through a prop, so the site writes it in STE.
- A button label is a verb: "Copy". A state label is a short word: "Pass", "Fail".
- A label for a screen reader names the action and the result. `ModeSwitch` uses the shown text, a colon and the action from `toDark` or `toLight`.
- A count text uses a template, for example the `count` prop of `FilterBar` with `{shown}` and `{total}`.
- Give the unit after each number. A chart takes the unit as a prop or as a field of each row.
- Use `percent` from the package for a percent. It rounds half to even (`behaviours/charts.ts`).

### Markdown files of the package

- Each Markdown file starts with a frontmatter block of `description`, `tags` and `timestamp`. The timestamp is the time of creation and does not change.
- An `AGENTS.md` file has a **Bottom line**, a **Why** part and a **How** part.
- Do not copy a count, a value or a line number. Name the source file instead.
