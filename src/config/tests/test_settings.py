from pathlib import Path

import pytest

from config import BAD_CONFIG, MODELS_PATH, ConfigError, Settings, load_models

ENV = {
    "REFGAP_PROVIDER": " openrouter ",
    "REFGAP_MODEL": "",
    "REFGAP_LOG_LEVEL": "debug",
    "REFGAP_TRACE": "console",
    "REFGAP_METRICS": "console",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "collector.test:4318",
    "AUDIT_HMAC_KEY": "test-audit-key-not-a-secret",
    "REFGAP_API_USER": "test-api-user",
    "REFGAP_API_PASSWORD": "test-api-password",
    "REFGAP_TLS_CERT": "synthetic/cert.pem",
    "REFGAP_TLS_KEY": "synthetic/key.pem",
    "ROUTER_API_KEY": "test-router-key",
    "HOME": "/home/test",
}


@pytest.mark.req("R-M10")
def test_settings_read_each_variable_of_the_app_and_no_other() -> None:
    settings = Settings.from_env(ENV)
    assert (settings.provider, settings.model) == ("openrouter", None)
    assert (settings.log_level, settings.trace_mode) == ("debug", "console")
    assert settings.audit_key == "test-audit-key-not-a-secret"
    assert settings.metrics_mode == "console"
    assert settings.otlp_endpoint == "collector.test:4318"
    assert (settings.api_user, settings.api_password) == ("test-api-user", "test-api-password")
    assert (settings.tls_cert, settings.tls_key) == ("synthetic/cert.pem", "synthetic/key.pem")
    assert dict(settings.keys) == {"ROUTER_API_KEY": "test-router-key"}


@pytest.mark.req("R-M10")
def test_settings_never_show_a_secret() -> None:
    shown = repr(Settings.from_env(ENV))
    assert "test-audit-key-not-a-secret" not in shown
    assert "test-router-key" not in shown
    assert "test-api-user" not in shown
    assert "test-api-password" not in shown


@pytest.mark.req("R-M10")
def test_an_empty_environment_gives_no_default_key() -> None:
    settings = Settings.from_env({})
    assert (settings.audit_key, dict(settings.keys)) == ("", {})
    assert (settings.api_user, settings.api_password) == ("", "")
    assert (settings.tls_cert, settings.tls_key) == ("", "")


@pytest.mark.req("R-M10")
def test_a_route_key_name_must_end_with_api_key(tmp_path: Path) -> None:
    models = tmp_path / "models.yaml"
    models.write_text(MODELS_PATH.read_text(encoding="utf-8").replace("ROUTER_API_KEY", "HOME"), encoding="utf-8")
    with pytest.raises(ConfigError) as error:
        load_models(models)
    assert error.value.code == BAD_CONFIG
