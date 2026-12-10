from dataclasses import replace

import pytest

from bundle.adapter import load_bundle
from config import Settings, load_models, resolve
from config.files import load_prompt, load_rules
from kernel import Code
from pipeline import RULES_ONLY, Deps, check
from pipeline.tests.test_pipeline import BUNDLE
from pipeline.tests.test_retry import FlakyFactory
from pipeline.wiring import MAX_TEXT_CHARS

pytestmark = pytest.mark.req("R-M9")


def _deps(factory: FlakyFactory) -> Deps:
    config = load_models()
    return Deps(factory, config, load_rules(), load_prompt(), resolve(config, Settings()))


def _text(size: int) -> str:
    return ("Synthetic referral text. " * (size // 25 + 1))[:size]


def test_outcome_a_text_of_20000_characters_gives_rules_only_with_text_too_long_and_no_model_call() -> None:
    factory = FlakyFactory(fails=0)
    referral = replace(load_bundle(BUNDLE), text=_text(20_000))
    checked = check(referral, _deps(factory))
    assert factory.calls == []
    assert (checked.output.degraded, checked.route, checked.failure) == (True, RULES_ONLY, Code.TEXT_TOO_LONG)


def test_outcome_a_text_at_the_limit_goes_to_the_model() -> None:
    factory = FlakyFactory(fails=0)
    referral = replace(load_bundle(BUNDLE), text=_text(MAX_TEXT_CHARS))
    checked = check(referral, _deps(factory))
    assert (len(factory.calls), checked.failure) == (1, None)
