import pytest

from api.status import HTTP_STATUS, START_EXIT
from kernel import CheckState, Code

pytestmark = pytest.mark.req("R-M8")


def test_each_code_and_each_state_has_one_http_status() -> None:
    assert set(HTTP_STATUS) == set(Code) | set(CheckState)
    assert {HTTP_STATUS[state] for state in CheckState} == {200}


@pytest.mark.parametrize(
    ("code", "status"),
    [
        (Code.OK, 200),
        (Code.UNSUPPORTED_MEDIA_TYPE, 415),
        (Code.BODY_TOO_LARGE, 413),
        (Code.BAD_BUNDLE, 422),
        (Code.BAD_REQUEST, 422),
        (Code.NOT_FOUND, 404),
        (Code.METHOD_NOT_ALLOWED, 405),
        (Code.UNAUTHORIZED, 401),
        (Code.INTERNAL_ERROR, 500),
        (Code.AUDIT_UNAVAILABLE, 503),
        (Code.MODEL_NOT_READY, 503),
    ],
)
def test_the_http_status_values_stay_the_same(code: Code, status: int) -> None:
    assert HTTP_STATUS[code] == status


def test_each_start_fault_has_one_exit_code() -> None:
    assert (START_EXIT[Code.AUDIT_KEY_MISSING], START_EXIT[Code.REMOTE_ROUTE_REFUSED], START_EXIT[Code.BAD_CONFIG]) == (
        3,
        2,
        2,
    )


@pytest.mark.req("R-M10")
def test_a_missing_api_credential_is_a_start_fault_with_exit_2() -> None:
    assert START_EXIT[Code.API_AUTH_MISSING] == 2


@pytest.mark.req("R-M10")
def test_a_bad_tls_config_is_a_start_fault_with_exit_2_and_status_500() -> None:
    assert (START_EXIT[Code.BAD_TLS_CONFIG], HTTP_STATUS[Code.BAD_TLS_CONFIG]) == (2, 500)
