---
description: "The decision to write all text of the project in Simplified Technical English and to check it with a lint in make check."
tags: [adr, docs]
timestamp: 2026-12-10T10:27:49Z
---

# ADR 0006: Simplified Technical English for all text

**Bottom line:** all text of the project is in Simplified Technical English (STE). STE is the standard of the AeroSpace and Defence Industries Association of Europe (ASD), ASD-STE100. The lint `make lint-style` checks each Markdown file in `make check`. Only the generated `docs/history/ai-work-log.md` turns the lint off.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-10 |
| Requirement | None. The style of the text does not change the behaviour of the product |
| Source | `AGENTS.md` (hard rule 14), `Makefile` (`lint-style`), `CONTRIBUTING.md` (the PR body) |

## Context

People and agents read the docs, the `AGENTS.md` files, the commit messages and the PR bodies. Some readers do not have English as a first language. An agent reads each `AGENTS.md` file before a change, so a long or vague sentence costs context and can cause a wrong action. A clinical reader must find the point of a doc fast. A style that only a person checks drifts from file to file.

## Options

1. **No style rule.** Each author writes in a personal style. The text is not the same from file to file, and nothing checks it.
2. **A style guide in a doc only.** The rules are clear, but a person must check each file. A reviewer misses faults, and an agent can ignore the guide.
3. **STE with a lint in `make check`.** The rules come from a published standard. A lint checks the mechanical rules on each file before each commit.

## Decision

Option 3.

- All text is in STE: each Markdown file, each docstring, each commit message and each PR body.
- Each file and each section starts with the bottom line: the point, the decision or the action.
- An instruction has at most 20 words. A description has at most 25 words. Use the active voice and the imperative.
- Use one word for one meaning. Do not use the vague words that the style lint lists. Give exact numbers with their units.
- `make lint-style` runs `devkit_lints.lint_style` from the `agentic-dev-kit` on each Markdown file. `make check` runs it.
- The skill `house-rules:ste` writes, rewrites and audits text in STE.
- A quote from a source document keeps its words. Tables, code blocks and command lines are not checked for sentence length.
- Only the generated `docs/history/ai-work-log.md` has the line `lint-style: off`.

## Consequences

- **Faster reading.** A person or an agent finds the point in the first sentence. Short sentences need less context.
- **The same text in each file.** The lint finds a fault before the commit, so a reviewer does not check the style.
- **Exact text.** A number with its unit replaces a vague word such as "fast" or "many".
- **More effort to write.** An author must split long sentences and choose simple words. The `house-rules:ste` skill helps.
- **The lint checks only the mechanical rules.** A person still checks that each word has one meaning across files.
- **An open gap.** No gate stops a `lint-style: off` line in a hand-written file. `TODO.md` holds this item.
