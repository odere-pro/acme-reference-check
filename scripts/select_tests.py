from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import tomllib
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import grimp
from devkit_lints.changed_files import BaseError, changed_files
from grimp.exceptions import GrimpException

ROOT = Path(__file__).resolve().parents[1]
EVAL_NOTE = "run `make eval-check` locally"
FIXED_HOMES = ("scripts/tests", "data/tests", "ops/tests")
HOME = re.compile(r"^(src/[^/]+/tests|scripts/tests|data/tests|ops/tests|eval/tests)/")
COMPONENT = re.compile(r"^web/packages/ui/(?:components|layouts)/([^/]+)/")
Importers = Callable[[str], set[str]]
FAULTS = (
    BaseError,
    GrimpException,
    OSError,
    ValueError,
    LookupError,
    TypeError,
    AttributeError,
    RuntimeError,
    SyntaxError,
)


@dataclass
class Plan:
    base: str
    full: bool = False
    python: set[str] = field(default_factory=set)
    vitest: bool = False
    e2e: set[str] = field(default_factory=set)
    reasons: list[dict[str, Any]] = field(default_factory=list)

    def add(
        self,
        path: str,
        rule: str,
        python: Iterable[str] = (),
        vitest: bool = False,
        e2e: Iterable[str] = (),
        full: bool = False,
    ) -> None:
        python, e2e = sorted(set(python)), sorted(set(e2e))
        self.python.update(python)
        self.e2e.update(e2e)
        self.vitest |= vitest
        self.full |= full
        selects = python + (["vitest"] if vitest else []) + e2e + (["full"] if full else [])
        self.reasons.append({"path": path, "rule": rule, "selects": selects})

    def as_json(self, homes: list[str]) -> dict[str, Any]:
        kept = sorted(p for p in self.python if not any(p.startswith(f"{h}/") for h in self.python))
        python = homes if self.full else kept
        e2e = ["all"] if self.full or "all" in self.e2e else sorted(self.e2e)
        return {
            "full": self.full,
            "python": python,
            "vitest": self.full or self.vitest,
            "e2e": e2e,
            "reasons": self.reasons,
            "base": self.base,
        }


def pattern(glob: str) -> re.Pattern[str]:
    text = re.escape(glob).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*")
    return re.compile(text.replace(r"\*", "[^/]*").replace(r"\?", "[^/]") + r"\Z")


def first(rules: list[dict[str, Any]], path: str) -> dict[str, Any] | None:
    return next((r for r in rules if pattern(r["glob"]).match(path)), None)


def names(path: Path) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            found.add(node.module)
            found.update(f"{node.module}.{a.name}" for a in node.names)
    return {".".join(n.split(".")[: i + 1]) for n in found for i in range(n.count(".") + 1)}


def eval_marked(path: Path) -> bool:
    nodes = ast.walk(ast.parse(path.read_text(encoding="utf-8")))
    marks = (n for n in nodes if isinstance(n, ast.Attribute) and n.attr == "eval")
    return any(getattr(n.value, "attr", "") == "mark" for n in marks)


def homes_of(root: Path) -> list[str]:
    src = sorted(p.relative_to(root).as_posix() for p in root.glob("src/*/tests") if p.is_dir())
    return src + [h for h in FIXED_HOMES if (root / h).is_dir()]


def grimp_importers(root: Path) -> Importers:
    graph: list[Any] = []

    def importers(module: str) -> set[str]:
        if not graph:
            sys.path.insert(0, str(root / "src"))
            config = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
            graph.append(grimp.build_graph(*config["tool"]["importlinter"]["root_packages"], cache_dir=None))
        found = graph[0]
        return set(found.find_downstream_modules(module)) if module in found.modules else set()

    return importers


class Selector:
    def __init__(self, root: Path, table: dict[str, Any], importers: Importers) -> None:
        self.root, self.importers = root, importers
        self.full_globs: list[str] = table.get("full", [])
        self.rules: list[dict[str, Any]] = table.get("rules", [])
        self.homes = homes_of(root)
        self.tests = {h: [names(p) for p in sorted((root / h).rglob("*.py"))] for h in self.homes}
        self.scripts = {p.stem: names(p) for p in sorted((root / "scripts").glob("*.py"))}

    def reach(self, modules: Iterable[str]) -> set[str]:
        hit: set[str] = set()
        for module in modules:
            hit |= {module} | (self.importers(module) if module not in self.scripts else set())
        grown = True
        while grown:
            new = {s for s, used in self.scripts.items() if s not in hit and used & hit}
            grown, hit = bool(new), hit | new
        tops = {f"src/{m.split('.')[0]}/tests" for m in hit}
        return {h for h in self.homes if h in tops or any(used & hit for used in self.tests[h])}

    def classify(self, path: str, plan: Plan) -> None:
        glob = next((g for g in self.full_globs if pattern(g).match(path)), None)
        if glob:
            return plan.add(path, f"global file {glob}", full=True)
        if path.startswith("web/"):
            return self.web(path, plan)
        home = HOME.match(path)
        if home:
            return self.in_tests(path, home.group(1), plan)
        module = self.module(path)
        if module:
            return plan.add(path, "import graph", python=self.reach([module]))
        rule = first(self.rules, path)
        if rule is None:
            return plan.add(path, "unknown path", full=True)
        python = set(rule.get("python", [])) | self.reach(rule.get("modules", []))
        text = f"table {rule['glob']}" + (f": {rule['note']}" if "note" in rule else "")
        plan.add(path, text, python, rule.get("vitest", False), rule.get("e2e", []), rule.get("full", False))

    def module(self, path: str) -> str | None:
        parts = path.removesuffix(".py").split("/")
        if not path.endswith(".py") or parts[0] not in ("src", "scripts") or len(parts) < 2:
            return None
        if parts[0] == "scripts":
            return parts[1] if len(parts) == 2 else None
        return ".".join(p for p in parts[1:] if p != "__init__")

    def in_tests(self, path: str, home: str, plan: Plan) -> None:
        if home == "eval/tests":
            return plan.add(path, f"eval test: {EVAL_NOTE}")
        file = self.root / path
        if not (Path(path).name.startswith("test_") and path.endswith(".py") and file.is_file()):
            return plan.add(path, "file in a tests folder", python=[home])
        if eval_marked(file):
            return plan.add(path, f"eval-marked test: {EVAL_NOTE}")
        plan.add(path, "test file", python=[path])

    def web(self, path: str, plan: Plan) -> None:
        component = COMPONENT.match(path)
        if component:
            return plan.add(path, "design system component or layout", vitest=True, e2e=[f"@ds:{component.group(1)}"])
        if path == "web/src/pages/index.astro":
            return plan.add(path, "site page", vitest=True, e2e=["@page:home"])
        plan.add(path, "web file", vitest=True, e2e=["all"])

    def plan(self, changed: Iterable[str], base: str, full: bool = False) -> Plan:
        plan = Plan(base)
        if full:
            plan.add("*", "FULL=1", full=True)
        for path in changed:
            self.classify(path, plan)
        return plan


def build(root: Path, base: str, full: bool, importers: Importers | None = None) -> dict[str, Any]:
    homes = homes_of(root)
    try:
        table = tomllib.loads((root / "devkit.toml").read_text(encoding="utf-8")).get("select", {})
        selector = Selector(root, table, importers or grimp_importers(root))
        changed = [] if full else [c.path for c in changed_files(root, base)]
        return selector.plan(changed, base, full).as_json(homes)
    except FAULTS as error:
        plan = Plan(base)
        plan.add("*", f"selector error {type(error).__name__}", full=True)
        return plan.as_json(homes)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Select the tests that a change can reach.")
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--out", type=Path, default=ROOT / "out" / "plan.json")
    args = parser.parse_args(argv)
    result = build(ROOT, args.base, args.full)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for reason in result["reasons"]:
        print(f"plan: {reason['path']} [{reason['rule']}] -> {', '.join(reason['selects']) or 'no test'}")
    count = "all" if result["full"] else len(result["python"])
    e2e = ",".join(result["e2e"]) or "none"
    print(f"plan: full={result['full']} python={count} vitest={result['vitest']} e2e={e2e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
