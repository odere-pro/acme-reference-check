"""A log line holds an event name, IDs, codes, counts and flags. It holds no referral text and no record text."""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import IO

from audit import TOKEN_RE

LOGGER_NAME = "refgap"
LEVEL_ENV = "REFGAP_LOG_LEVEL"
DEFAULT_LEVEL = "INFO"
LEVELS = {"DEBUG": logging.DEBUG, "INFO": logging.INFO, "WARNING": logging.WARNING, "ERROR": logging.ERROR}
EXIT_BAD_LOG_LEVEL = 2

Value = str | int | float | bool | None


class BadLogLevel(Exception):
    code = "bad_log_level"
    exit_code = EXIT_BAD_LOG_LEVEL

    def __init__(self) -> None:
        super().__init__(self.code)


class LogFieldError(ValueError):
    code = "log_bad_field"

    def __init__(self, field: str) -> None:
        super().__init__(f"{self.code}: {field}")
        self.field = field


def _checked(name: str, value: Value) -> Value:
    if value is None or isinstance(value, bool | int | float):
        return value
    if TOKEN_RE.fullmatch(value):
        return value
    raise LogFieldError(name)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        fields = getattr(record, "fields", {})
        stamp = datetime.fromtimestamp(record.created, UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        line = {"ts": stamp, "level": record.levelname.lower(), "event": record.getMessage(), **fields}
        return json.dumps(line, ensure_ascii=True, separators=(",", ":"))


class LiveStderr(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        try:
            sys.stderr.write(self.format(record) + "\n")
        except (OSError, ValueError):
            self.handleError(record)


def logger() -> logging.Logger:
    return logging.getLogger(LOGGER_NAME)


def event(name: str, level: int = logging.INFO, **fields: Value) -> None:
    clean = {key: _checked(key, value) for key, value in fields.items()}
    logger().log(level, _checked("event", name), extra={"fields": clean})


def setup_logging(env: Mapping[str, str], stream: IO[str] | None = None) -> logging.Logger:
    name = env.get(LEVEL_ENV, "").strip().upper() or DEFAULT_LEVEL
    if name not in LEVELS:
        raise BadLogLevel
    handler: logging.Handler = logging.StreamHandler(stream) if stream is not None else LiveStderr()
    handler.setFormatter(JsonFormatter())
    log = logger()
    for old in list(log.handlers):
        log.removeHandler(old)
    log.addHandler(handler)
    log.setLevel(LEVELS[name])
    log.propagate = False
    return log
