---
description: "The generated mutation score of the decision code in validate, merge and rules, with each surviving mutant."
tags: [generated, results]
timestamp: 2026-12-09T22:43:49Z
---

# Mutation test: .

- Date: 2026-12-14
- Score: 98.0 percent (294 of 300 mutants killed)
- Threshold: 80 percent (the script exits 1 below it)
- Target: 90 percent (met)
- Command: `python -m devkit_lints.mutation --app .` (opt-in, not in `make check`)

## Survivors (6)

- `validate.quotes.x__check__mutmut_28`: `return Item(element=item.element, status="unclear", quote=None)` became `return Item(element=item.element, status="unclear", )`.
- `validate.quotes.x__question__mutmut_9`: `if item.element != QUESTION_ELEMENT or item.status != "present" or QUESTION_MARK in (item.quote or ""):` became `if item.element != QUESTION_ELEMENT or item.status != "present" or QUESTION_MARK in (item.quote or "XXXX"):`.
- `validate.quotes.x__sentence_around__mutmut_19`: `after = SENTENCE_END.search(body, max(end - 1, start))` became `after = SENTENCE_END.search(body, max(end - 2, start))`.
- `validate.quotes.x__sentence_around__mutmut_8`: `before = [m.end() for m in SENTENCE_END.finditer(body, 0, start)]` became `before = [m.end() for m in SENTENCE_END.finditer(body, 1, start)]`.
- `validate.quotes.x_validate__mutmut_12`: `checked = {name: _question(_check(item, body, terms.get(name, ()))) for name, item in items.items()}` became `checked = {name: _question(_check(item, body, terms.get(name, None))) for name, item in items.items()}`.
- `validate.quotes.x_validate__mutmut_14`: `checked = {name: _question(_check(item, body, terms.get(name, ()))) for name, item in items.items()}` became `checked = {name: _question(_check(item, body, terms.get(name, ))) for name, item in items.items()}`.
