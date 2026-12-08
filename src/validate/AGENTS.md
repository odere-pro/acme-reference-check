---
description: "Quote check: a model quote is evidence only when code finds it in the text that was sent."
tags: [agents, validate]
timestamp: 2026-12-08T20:09:26Z
---

# validate

**Bottom line:** the quote check. Code accepts a model quote only when the quote is in the sent text. Each other quote becomes `unclear`.

## Why

A model can invent a quote or copy a quote from an attack text. Code checks each quote before the output uses it (R-M6, R-M12).

## How

| File | What it holds |
|---|---|
| `quotes.py` | `validate`, `collapse`, `in_instruction`, `Validated` |

- **Rule 1:** the quote must be in the sent text. Code collapses whitespace in both before the compare.
- **Rule 2:** a quote inside an instruction-like sentence is not evidence.
- **Rule 3:** a `present` clinical question needs a question mark in its quote. Without one it is `unclear`, and the quote stays.
- **Result:** a bad quote gives `unclear` with no quote. `Validated.rejected` counts the quotes that code changed.
- **Run:** `uv run pytest src/validate`: runs the tests of this folder.
- **Tests:** `src/validate/tests/`: each rule, with a hand-made bad quote.
- **Docs:** [compiled spec](../../spec/02-compiled-spec.md) for R-M6 and R-M12.
