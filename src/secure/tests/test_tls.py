import pytest

from secure import BadTlsConfig, SecureError, TlsConfig, codes

pytestmark = pytest.mark.req("R-M10")

CERT = "synthetic/cert.pem"
KEY = "synthetic/key.pem"


def test_no_paths_give_no_tls() -> None:
    tls = TlsConfig()
    assert tls.enabled is False
    assert (tls.cert, tls.key) == ("", "")


def test_both_paths_give_tls() -> None:
    tls = TlsConfig(f" {CERT} ", KEY)
    assert tls.enabled is True
    assert (tls.cert, tls.key) == (CERT, KEY)


@pytest.mark.parametrize(("cert", "key"), [(CERT, ""), ("", KEY), (CERT, "  "), ("  ", KEY)])
def test_one_path_alone_raises_bad_tls_config(cert: str, key: str) -> None:
    with pytest.raises(BadTlsConfig) as error:
        TlsConfig(cert, key)
    assert isinstance(error.value, SecureError)
    assert error.value.code == codes.BAD_TLS_CONFIG == "bad_tls_config"


def test_a_mapping_gives_the_same_tls_as_a_direct_build() -> None:
    assert TlsConfig.from_mapping({"cert": CERT, "key": KEY}) == TlsConfig(CERT, KEY)
    assert TlsConfig.from_mapping({}) == TlsConfig()


@pytest.mark.parametrize("mapping", [{"cert": CERT}, {"cert": 1, "key": KEY}, {"cert": CERT, "key": None}])
def test_a_bad_mapping_raises_bad_tls_config(mapping: dict[str, object]) -> None:
    with pytest.raises(BadTlsConfig):
        TlsConfig.from_mapping(mapping)


def test_the_tls_code_is_a_secure_code() -> None:
    assert codes.BAD_TLS_CONFIG in codes.CODES
