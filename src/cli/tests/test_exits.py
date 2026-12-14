import pytest

from cli.exits import EXIT_CODES
from kernel import CheckState, Code

pytestmark = pytest.mark.req("R-M8")


def test_each_code_and_each_state_has_one_exit_code() -> None:
    assert set(EXIT_CODES) == set(Code) | set(CheckState)
    assert {EXIT_CODES[state] for state in CheckState} == {0}


@pytest.mark.parametrize(
    ("code", "exit_code"),
    [
        (Code.OK, 0),
        (Code.INTERNAL_ERROR, 1),
        (Code.BAD_BUNDLE, 2),
        (Code.BAD_CONFIG, 2),
        (Code.KEY_MISSING, 2),
        (Code.BAD_LOG_LEVEL, 2),
        (Code.BAD_TRACE_MODE, 2),
        (Code.BAD_TLS_CONFIG, 2),
        (Code.AUDIT_KEY_MISSING, 3),
        (Code.AUDIT_WRITE_FAILED, 4),
    ],
)
def test_the_exit_codes_stay_the_same(code: Code, exit_code: int) -> None:
    assert EXIT_CODES[code] == exit_code
