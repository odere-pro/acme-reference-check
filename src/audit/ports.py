from __future__ import annotations

from typing import Protocol

from audit.line import AuditLine


class AuditSink(Protocol):
    def write(self, line: AuditLine) -> None: ...
