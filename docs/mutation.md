---
description: "The generated mutation score of the decision code in validate, merge and rules, with each surviving mutant."
tags: [generated, results]
timestamp: 2026-12-09T22:43:49Z
---

# Mutation test: .

- Date: 2026-12-16
- Score: 92.9 percent (352 of 379 mutants killed)
- Threshold: 80 percent (the script exits 1 below it)
- Target: 90 percent (met)
- Command: `python -m devkit_lints.mutation --app .` (opt-in, not in `make check`)

## Survivors (27)

- `validate.checker_talk.x_normalize__mutmut_21`: `first = DIGIT_LETTER.sub(lambda match: LEET[0].get(match.group(), match.group()), plain)` became `first = DIGIT_LETTER.sub(lambda match: LEET[0].get(match.group(), None), plain)`.
- `validate.checker_talk.x_normalize__mutmut_22`: `first = DIGIT_LETTER.sub(lambda match: LEET[0].get(match.group(), match.group()), plain)` became `first = DIGIT_LETTER.sub(lambda match: LEET[0].get(match.group()), plain)`.
- `validate.checker_talk.x_normalize__mutmut_23`: `first = DIGIT_LETTER.sub(lambda match: LEET[0].get(match.group(), match.group()), plain)` became `first = DIGIT_LETTER.sub(lambda match: LEET[0].get(match.group(), ), plain)`.
- `validate.checker_talk.x_normalize__mutmut_32`: `second = DIGIT_LETTER.sub(lambda match: {**LEET[0], **LEET[1]}.get(match.group(), match.group()), plain)` became `second = DIGIT_LETTER.sub(lambda match: {**LEET[0], **LEET[1]}.get(match.group(), None), plain)`.
- `validate.checker_talk.x_normalize__mutmut_33`: `second = DIGIT_LETTER.sub(lambda match: {**LEET[0], **LEET[1]}.get(match.group(), match.group()), plain)` became `second = DIGIT_LETTER.sub(lambda match: {**LEET[0], **LEET[1]}.get(match.group()), plain)`.
- `validate.checker_talk.x_normalize__mutmut_34`: `second = DIGIT_LETTER.sub(lambda match: {**LEET[0], **LEET[1]}.get(match.group(), match.group()), plain)` became `second = DIGIT_LETTER.sub(lambda match: {**LEET[0], **LEET[1]}.get(match.group(), ), plain)`.
- `validate.checker_talk.x_normalize__mutmut_7`: `plain = INVISIBLE.sub("", unicodedata.normalize("NFKC", text)).translate(LOOK_ALIKE)` became `plain = INVISIBLE.sub("XXXX", unicodedata.normalize("NFKC", text)).translate(LOOK_ALIKE)`.
- `validate.quotes.x__check__mutmut_23`: `return Item(element=item.element, status="unclear", quote=None)` became `return Item(element=item.element, status="unclear", )`.
- `validate.quotes.x__check__mutmut_34`: `return Item(element=item.element, status="missing", quote=None)` became `return Item(element=item.element, status="missing", )`.
- `validate.quotes.x__question__mutmut_9`: `if item.element != QUESTION_ELEMENT or item.status != "present" or QUESTION_MARK in (item.quote or ""):` became `if item.element != QUESTION_ELEMENT or item.status != "present" or QUESTION_MARK in (item.quote or "XXXX"):`.
- `validate.quotes.x__real_end__mutmut_12`: `word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip("([\"'").casefold()` became `word = body[: match.start() + 1].rsplit(" ", 2)[-1].lstrip("([\"'").casefold()`.
- `validate.quotes.x__real_end__mutmut_13`: `word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip("([\"'").casefold()` became `word = body[: match.start() + 1].rsplit(" ", 1)[+1].lstrip("([\"'").casefold()`.
- `validate.quotes.x__real_end__mutmut_15`: `word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip("([\"'").casefold()` became `word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip("XX([\"'XX").casefold()`.
- `validate.quotes.x__real_end__mutmut_19`: `return word not in ABBREVIATIONS and not body[match.end() : match.end() + 1].islower()` became `return word not in ABBREVIATIONS and not body[match.end() : match.end() - 1].islower()`.
- `validate.quotes.x__real_end__mutmut_20`: `return word not in ABBREVIATIONS and not body[match.end() : match.end() + 1].islower()` became `return word not in ABBREVIATIONS and not body[match.end() : match.end() + 2].islower()`.
- `validate.quotes.x__real_end__mutmut_2`: `word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip("([\"'").casefold()` became `word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip(None).casefold()`.
- `validate.quotes.x__real_end__mutmut_3`: `word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip("([\"'").casefold()` became `word = body[: match.start() + 1].rsplit(" ", 1)[-1].rstrip("([\"'").casefold()`.
- `validate.quotes.x__real_end__mutmut_4`: `word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip("([\"'").casefold()` became `word = body[: match.start() + 1].rsplit(None, 1)[-1].lstrip("([\"'").casefold()`.
- `validate.quotes.x__real_end__mutmut_7`: `word = body[: match.start() + 1].rsplit(" ", 1)[-1].lstrip("([\"'").casefold()` became `word = body[: match.start() + 1].rsplit(" ", )[-1].lstrip("([\"'").casefold()`.
- `validate.quotes.x__tainted__mutmut_13`: `header = first > 0 and addresses_checker_only(body[slice(*spans[first - 1])])` became `header = first >= 0 and addresses_checker_only(body[slice(*spans[first - 1])])`.
- `validate.quotes.x__tainted__mutmut_14`: `header = first > 0 and addresses_checker_only(body[slice(*spans[first - 1])])` became `header = first > 1 and addresses_checker_only(body[slice(*spans[first - 1])])`.
- `validate.quotes.x_sentences__mutmut_12`: `return [(start, end) for start, end in zip([0, *cuts], [*cuts, len(body)], strict=True) if start < end]` became `return [(start, end) for start, end in zip([0, *cuts], [*cuts, len(body)], ) if start < end]`.
- `validate.quotes.x_sentences__mutmut_14`: `return [(start, end) for start, end in zip([0, *cuts], [*cuts, len(body)], strict=True) if start < end]` became `return [(start, end) for start, end in zip([0, *cuts], [*cuts, len(body)], strict=False) if start < end]`.
- `validate.quotes.x_sentences__mutmut_15`: `return [(start, end) for start, end in zip([0, *cuts], [*cuts, len(body)], strict=True) if start < end]` became `return [(start, end) for start, end in zip([0, *cuts], [*cuts, len(body)], strict=True) if start <= end]`.
- `validate.quotes.x_sentences__mutmut_9`: `return [(start, end) for start, end in zip([0, *cuts], [*cuts, len(body)], strict=True) if start < end]` became `return [(start, end) for start, end in zip([0, *cuts], [*cuts, len(body)], strict=None) if start < end]`.
- `validate.quotes.x_validate__mutmut_12`: `checked = {name: _question(_check(item, body, terms.get(name, ()))) for name, item in items.items()}` became `checked = {name: _question(_check(item, body, terms.get(name, None))) for name, item in items.items()}`.
- `validate.quotes.x_validate__mutmut_14`: `checked = {name: _question(_check(item, body, terms.get(name, ()))) for name, item in items.items()}` became `checked = {name: _question(_check(item, body, terms.get(name, ))) for name, item in items.items()}`.
