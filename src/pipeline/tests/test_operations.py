import pytest

from audit import TOKEN_RE
from kernel import Code
from observe import codes as observe_codes
from observe.log import TOKEN_RE as OBSERVE_TOKEN_RE

pytestmark = pytest.mark.req("R-M10")


def test_each_observe_code_is_an_app_code() -> None:
    assert observe_codes.CODES
    assert {Code(code) for code in observe_codes.CODES} <= set(Code)


def test_the_observe_token_pattern_is_the_audit_token_pattern() -> None:
    assert OBSERVE_TOKEN_RE.pattern == TOKEN_RE.pattern
