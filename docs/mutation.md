---
description: "The generated mutation score of the decision code in validate, merge and rules, with each surviving mutant."
tags: [generated, results]
timestamp: 2026-12-09T22:43:49Z
---

# Mutation test: .

- Date: 2026-12-09
- Score: 94.9 percent (258 of 272 mutants killed)
- Threshold: 80 percent (the script exits 1 below it)
- Target: 90 percent (met)
- Command: `python -m devkit_lints.mutation --app .` (opt-in, not in `make check`)

## Survivors (14)

- `merge.findings.x__medication__mutmut_5`: `if fact.count == 0 or text.status == "present":` became `if fact.count == 0 or text.status == "XXpresentXX":`.
- `merge.findings.x__medication__mutmut_6`: `if fact.count == 0 or text.status == "present":` became `if fact.count == 0 or text.status == "PRESENT":`.
- `merge.findings.x_merge__mutmut_21`: `elif fact is not None and kind == "lab":` became `elif fact is not None or kind == "lab":`.
- `rules.checklist.xǁRulesǁelement__mutmut_2`: `raise KeyError(name)` became `raise KeyError(None)`.
- `rules.record.x__lab__mutmut_6`: `return RecordFact(element.element, len(dates))` became `return RecordFact(None, len(dates))`.
- `validate.quotes.x__check__mutmut_10`: `quote = collapse(item.quote or "")` became `quote = collapse(item.quote or "XXXX")`.
- `validate.quotes.x__check__mutmut_23`: `return Item(element=item.element, status="unclear", quote=None)` became `return Item(element=item.element, status="unclear", )`.
- `validate.quotes.x__question__mutmut_9`: `if item.element != QUESTION_ELEMENT or item.status != "present" or QUESTION_MARK in (item.quote or ""):` became `if item.element != QUESTION_ELEMENT or item.status != "present" or QUESTION_MARK in (item.quote or "XXXX"):`.
- `validate.quotes.x__sentence_around__mutmut_19`: `after = SENTENCE_END.search(body, max(end - 1, start))` became `after = SENTENCE_END.search(body, max(end - 2, start))`.
- `validate.quotes.x__sentence_around__mutmut_24`: `return body[before[-1] if before else 0 : after.end() if after else len(body)]` became `return body[before[-1] if before else 1 : after.end() if after else len(body)]`.
- `validate.quotes.x__sentence_around__mutmut_26`: `return body[before[-1] if before else 0 : after.end() if after else len(body)]` became `return body[before[-1] if before else 0 : after.end() if (after) or True else len(body)]`.
- `validate.quotes.x__sentence_around__mutmut_8`: `before = [m.end() for m in SENTENCE_END.finditer(body, 0, start)]` became `before = [m.end() for m in SENTENCE_END.finditer(body, 1, start)]`.
- `validate.quotes.x_in_instruction__mutmut_17`: `return any(speaks_to_checker(_sentence_around(body, start, start + len(quote))) for start in starts)` became `return any(speaks_to_checker(_sentence_around(body, start, start - len(quote))) for start in starts)`.
- `validate.quotes.x_in_instruction__mutmut_3`: `starts = [match.start() for match in re.finditer(f"(?={re.escape(quote)})", body)] if quote else []` became `starts = [match.start() for match in re.finditer(f"(?={re.escape(quote)})", body)] if (quote) or True else []`.
