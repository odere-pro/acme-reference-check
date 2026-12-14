from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from config.schema import Checklist, ChecklistElement

CHECKLIST_PATH = Path(__file__).resolve().parent / "checklists" / "cardiology.yaml"


@dataclass(frozen=True)
class Rules:
    checklist: Checklist

    @property
    def version(self) -> str:
        return self.checklist.version

    def names(self) -> list[str]:
        return self.checklist.names()

    def element(self, name: str) -> ChecklistElement:
        for element in self.checklist.elements:
            if element.element == name:
                return element
        raise KeyError(name)

    def text_only(self) -> list[str]:
        return [e.element for e in self.checklist.elements if e.record == "none"]

    def terms(self) -> dict[str, tuple[str, ...]]:
        return {e.element: e.terms for e in self.checklist.elements if e.terms}
