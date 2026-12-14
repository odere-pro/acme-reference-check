from __future__ import annotations

from secure import codes


class SecureError(Exception):
    code: str

    def __init__(self) -> None:
        super().__init__(self.code)


class BadSecureConfig(SecureError):
    code = codes.BAD_CONFIG


class BadTlsConfig(SecureError):
    code = codes.BAD_TLS_CONFIG
