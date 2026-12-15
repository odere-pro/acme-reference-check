from __future__ import annotations

from dataclasses import dataclass, fields
from pathlib import Path

import yaml

from kernel import Code, CodedError

SERVER_PATH = Path(__file__).with_name("server.yaml")


class BadServerConfig(CodedError):
    code = Code.BAD_CONFIG


@dataclass(frozen=True)
class ServerPolicy:
    timeout_keep_alive_s: int = 5
    limit_concurrency: int = 16
    backlog: int = 64
    rate_per_minute: int = 60
    burst: int = 10
    ready_retry_s: int = 30

    def __post_init__(self) -> None:
        for item in fields(self):
            value = getattr(self, item.name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise BadServerConfig

    def uvicorn(self) -> dict[str, int]:
        return {
            "timeout_keep_alive": self.timeout_keep_alive_s,
            "limit_concurrency": self.limit_concurrency,
            "backlog": self.backlog,
        }


def load_server(path: Path = SERVER_PATH) -> ServerPolicy:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        raise BadServerConfig from None
    names = {item.name for item in fields(ServerPolicy)}
    if not isinstance(raw, dict) or set(raw) - names:
        raise BadServerConfig
    return ServerPolicy(**raw)
