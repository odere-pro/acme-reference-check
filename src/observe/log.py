"""A log line holds an event name, IDs, codes, counts and flags. It holds no referral text and no record text."""

from __future__ import annotations

import json
import logging
import re
import sys
from datetime import UTC, datetime
from typing import IO

from observe.config import ObserveConfig
from observe.errors import LogFieldError
from observe.metrics import record

LOGGER_NAME = "refgap"
TOKEN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/+-]{0,99}")
LEVELS = {"DEBUG": logging.DEBUG, "INFO": logging.INFO, "WARNING": logging.WARNING, "ERROR": logging.ERROR}

Value = str | int | float | bool | None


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
    record(name, clean)


def setup_logging(level: str, stream: IO[str] | None = None) -> logging.Logger:
    name = ObserveConfig.from_mapping({"log_level": level}).log_level
    handler: logging.Handler = logging.StreamHandler(stream) if stream is not None else LiveStderr()
    handler.setFormatter(JsonFormatter())
    log = logger()
    for old in list(log.handlers):
        log.removeHandler(old)
    log.addHandler(handler)
    log.setLevel(LEVELS[name])
    log.propagate = False
    return log
