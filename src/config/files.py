from __future__ import annotations

import re
from pathlib import Path

from config.loader import load_checklist
from extract.step import PROMPT_PATH
from rules.checklist import CHECKLIST_PATH, Rules

FRONTMATTER = re.compile(r"\A---\n.*?\n---\n\n", re.DOTALL)


def load_rules(path: Path = CHECKLIST_PATH) -> Rules:
    """Load and schema-check the checklist. A bad file gives the code `bad_checklist`."""
    return Rules(load_checklist(path))


def load_prompt(path: Path = PROMPT_PATH) -> str:
    return FRONTMATTER.sub("", path.read_text(encoding="utf-8"), count=1)
