import pytest

from audit import TOKEN_RE
from kernel import SYSTEM_CLOCK, Code
from kernel.fakes import FixedClock
from observe import codes as observe_codes
from observe.log import TOKEN_RE as OBSERVE_TOKEN_RE
from resilience import Clock as ResilienceClock
from resilience import codes as resilience_codes
from secure import codes as secure_codes

pytestmark = pytest.mark.req("R-M10")


def test_each_observe_code_is_an_app_code() -> None:
    assert observe_codes.CODES
    assert {Code(code) for code in observe_codes.CODES} <= set(Code)


def test_the_observe_token_pattern_is_the_audit_token_pattern() -> None:
    assert OBSERVE_TOKEN_RE.pattern == TOKEN_RE.pattern


def test_each_resilience_code_is_an_app_code() -> None:
    assert resilience_codes.CODES
    assert {Code(code) for code in resilience_codes.CODES} <= set(Code)


def test_each_secure_code_is_an_app_code() -> None:
    assert secure_codes.CODES
    assert {Code(code) for code in secure_codes.CODES} <= set(Code)


def test_the_kernel_clocks_are_resilience_clocks() -> None:
    fixed: ResilienceClock = FixedClock()
    system: ResilienceClock = SYSTEM_CLOCK
    fixed.sleep(1.5)
    system.sleep(0.0)
    assert fixed.monotonic() == 1.5


def test_the_fixed_clock_refuses_a_negative_sleep() -> None:
    with pytest.raises(ValueError, match="negative_sleep"):
        FixedClock().sleep(-1.0)
