import dataclasses

import pytest

from observe import BadLogLevel, BadMetricsMode, BadTraceMode, ObserveConfig, ObserveError, codes

pytestmark = pytest.mark.req("R-M10")


def test_empty_mapping_gives_the_defaults() -> None:
    assert ObserveConfig.from_mapping({}) == ObserveConfig(log_level="INFO", trace_mode="")


def test_values_are_trimmed_and_normalised() -> None:
    config = ObserveConfig.from_mapping({"log_level": " debug ", "trace_mode": " Console "})
    assert config == ObserveConfig(log_level="DEBUG", trace_mode="console")


def test_config_is_frozen() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        ObserveConfig().log_level = "DEBUG"  # type: ignore[misc]


@pytest.mark.parametrize("value", ["loud", 3, None])
def test_bad_log_level_is_refused(value: object) -> None:
    with pytest.raises(BadLogLevel) as error:
        ObserveConfig.from_mapping({"log_level": value})
    assert error.value.code == codes.BAD_LOG_LEVEL


@pytest.mark.parametrize("value", ["jaeger", 1])
def test_bad_trace_mode_is_refused(value: object) -> None:
    with pytest.raises(BadTraceMode) as error:
        ObserveConfig.from_mapping({"trace_mode": value})
    assert error.value.code == codes.BAD_TRACE_MODE


def test_direct_construction_is_validated() -> None:
    with pytest.raises(BadLogLevel):
        ObserveConfig(log_level="info")


def test_errors_are_plain_and_carry_their_code_string() -> None:
    error = BadTraceMode()
    assert isinstance(error, ObserveError)
    assert type(error).__mro__[1:] == (ObserveError, Exception, BaseException, object)
    assert str(error) == "bad_trace_mode"


@pytest.mark.parametrize("value", ["prometheus", 1])
def test_bad_metrics_mode_is_refused(value: object) -> None:
    with pytest.raises(BadMetricsMode) as error:
        ObserveConfig.from_mapping({"metrics_mode": value})
    assert error.value.code == codes.BAD_METRICS_MODE


def test_metrics_mode_is_trimmed_and_normalised() -> None:
    assert ObserveConfig.from_mapping({"metrics_mode": " Console "}).metrics_mode == "console"
