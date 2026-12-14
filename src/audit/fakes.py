from __future__ import annotations

from audit.line import AuditLine, AuditWriteFailed


class MemoryAuditSink:
    def __init__(self, broken: bool = False) -> None:
        self.broken = broken
        self.lines: list[AuditLine] = []

    def write(self, line: AuditLine) -> None:
        if self.broken:
            raise AuditWriteFailed
        self.lines.append(line)
