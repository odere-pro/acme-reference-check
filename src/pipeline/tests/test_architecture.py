import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
SRC = ROOT / "src"
CORE = ["kernel", "privacy", "rules", "validate", "merge", "extract", "bundle/model.py"]
CLOCK_ADAPTER = SRC / "kernel" / "clock.py"
TIME_CALLS = {("time", "monotonic"), ("time", "time"), ("time", "perf_counter"), ("datetime", "now"), ("date", "today")}
TIME_CALLS |= {("datetime", "utcnow"), ("datetime", "today")}


def _core_files() -> list[Path]:
    files: list[Path] = []
    for part in CORE:
        path = SRC / part
        found = [path] if path.is_file() else sorted(path.rglob("*.py"))
        files += [f for f in found if "tests" not in f.relative_to(SRC).parts]
    return files


def _call_pair(node: ast.AST) -> tuple[str, str]:
    if not isinstance(node, ast.Attribute):
        return "", ""
    if isinstance(node.value, ast.Name):
        return node.value.id, node.attr
    if isinstance(node.value, ast.Attribute):
        return node.value.attr, node.attr
    return "", ""


def _direct_time(tree: ast.AST) -> list[str]:
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "time":
            found += [f"from time import {a.name}" for a in node.names]
        pair = _call_pair(node)
        if pair in TIME_CALLS:
            found.append(".".join(pair))
    return found


@pytest.mark.req("R-M9")
def test_the_core_gets_time_only_from_the_clock_port() -> None:
    hits = {
        str(path.relative_to(SRC)): calls
        for path in _core_files()
        if path != CLOCK_ADAPTER and (calls := _direct_time(ast.parse(path.read_text(encoding="utf-8"))))
    }
    assert hits == {}


@pytest.mark.req("R-M9")
def test_the_time_gate_finds_each_form_of_a_direct_call() -> None:
    text = "import time\nfrom time import sleep\nfrom datetime import date, datetime\n"
    text += "a = time.monotonic()\nb = datetime.now()\nc = date.today()\nimport datetime as d\ne = d.datetime.now()\n"
    assert sorted(_direct_time(ast.parse(text))) == [
        "date.today",
        "datetime.now",
        "datetime.now",
        "from time import sleep",
        "time.monotonic",
    ]


MAX_PORT_METHODS = 2


def _is_protocol(node: ast.ClassDef) -> bool:
    return any(isinstance(base, ast.Name) and base.id == "Protocol" for base in node.bases)


def _is_property(node: ast.FunctionDef) -> bool:
    return any(isinstance(d, ast.Name) and d.id == "property" for d in node.decorator_list)


def _protocols_outside_ports(src: Path) -> list[str]:
    found: list[str] = []
    for path in sorted(src.rglob("*.py")):
        if path.name == "ports.py" or "tests" in path.relative_to(src).parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ClassDef) and _is_protocol(node):
                found.append(f"{path.relative_to(src)}::{node.name}")
    return found


def _port_problems(src: Path) -> list[str]:
    problems: list[str] = []
    for ports in sorted(src.glob("*/ports.py")):
        feature = ports.parent
        if not (feature / "fakes.py").is_file():
            problems.append(f"{feature.name}: no fakes.py")
        if not list((feature / "tests").glob("test_*contract*.py")):
            problems.append(f"{feature.name}: no contract test")
        for node in ast.walk(ast.parse(ports.read_text(encoding="utf-8"))):
            body = getattr(node, "body", [])
            methods = [n for n in body if isinstance(n, ast.FunctionDef) and not _is_property(n)]
            if isinstance(node, ast.ClassDef) and _is_protocol(node) and len(methods) > MAX_PORT_METHODS:
                problems.append(f"{feature.name}.{node.name}: {len(methods)} methods")
    return problems


@pytest.mark.req("R-M10")
def test_each_port_has_a_fake_a_contract_test_and_a_narrow_interface() -> None:
    found = sorted(p.parent.name for p in SRC.glob("*/ports.py"))
    assert found == ["api", "audit", "extract", "gateway", "kernel", "resilience"]
    assert _port_problems(SRC) == []
    assert _protocols_outside_ports(SRC) == []


@pytest.mark.req("R-M10")
def test_the_port_gate_finds_each_problem(tmp_path: Path) -> None:
    feature = tmp_path / "wide"
    (feature / "tests").mkdir(parents=True)
    methods = "".join(f"    def m{i}(self) -> None: ...\n" for i in range(3))
    (feature / "ports.py").write_text(
        f"from typing import Protocol\nclass Wide(Protocol):\n{methods}", encoding="utf-8"
    )
    assert _port_problems(tmp_path) == ["wide: no fakes.py", "wide: no contract test", "wide.Wide: 3 methods"]
    (feature / "door.py").write_text(
        "from typing import Protocol\nclass Door(Protocol):\n    x: int\n", encoding="utf-8"
    )
    assert _protocols_outside_ports(tmp_path) == ["wide/door.py::Door"]


PLAIN_WORDS = {"ok", "error"}
OPERATIONS = ("observe", "secure", "resilience")
CODES_FILES = {SRC / "kernel" / "codes.py", *(SRC / name / "codes.py" for name in OPERATIONS)}


def _code_values() -> set[str]:
    from kernel import Code

    return {code.value for code in Code} - PLAIN_WORDS


def _code_literals(tree: ast.AST, values: set[str]) -> list[str]:
    return sorted(node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and node.value in values)


@pytest.mark.req("R-M8")
def test_a_code_is_a_member_of_code_and_not_a_string() -> None:
    values = _code_values()
    hits = {
        str(path.relative_to(SRC)): found
        for path in sorted(SRC.rglob("*.py"))
        if path not in CODES_FILES and "tests" not in path.relative_to(SRC).parts
        if (found := _code_literals(ast.parse(path.read_text(encoding="utf-8")), values))
    }
    assert hits == {}


@pytest.mark.req("R-M8")
def test_the_literal_gate_finds_a_code_string() -> None:
    tree = ast.parse('A = "pii_refused"\nB = "ok"\nC = "plain text"\n')
    assert _code_literals(tree, _code_values()) == ["pii_refused"]


MASK_FILE = SRC / "privacy" / "mask.py"


def _masked_text_calls(tree: ast.AST) -> int:
    return sum(
        1
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "MaskedText"
    )


@pytest.mark.req("R-M4")
def test_only_privacy_makes_masked_text_and_the_model_gets_only_masked_text() -> None:
    from typing import get_type_hints

    from extract import extract, fence
    from gateway import Gateway
    from privacy import MaskedText

    makers = [
        str(path.relative_to(SRC))
        for path in sorted(SRC.rglob("*.py"))
        if path != MASK_FILE and _masked_text_calls(ast.parse(path.read_text(encoding="utf-8")))
    ]
    assert makers == []
    assert get_type_hints(Gateway.call)["text"] is MaskedText
    assert get_type_hints(extract)["masked"] is MaskedText
    assert get_type_hints(fence)["masked"] is MaskedText


@pytest.mark.req("R-M4")
def test_the_masked_text_gate_finds_a_call() -> None:
    assert _masked_text_calls(ast.parse('x = MaskedText("text")\ny = str("a")\n')) == 1


ENTRY_POINTS = ("cli", "api")


def _env_reads(tree: ast.AST) -> int:
    reads = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            reads += node.value.id == "os" and node.attr in {"environ", "getenv"}
        if isinstance(node, ast.ImportFrom) and node.module == "os":
            reads += any(alias.name in {"environ", "getenv"} for alias in node.names)
    return reads


@pytest.mark.req("R-M10")
def test_only_the_entry_points_read_the_environment() -> None:
    readers = [
        str(path.relative_to(SRC))
        for path in sorted(SRC.rglob("*.py"))
        if "tests" not in path.parts
        and path.relative_to(SRC).parts[0] not in ENTRY_POINTS
        and _env_reads(ast.parse(path.read_text(encoding="utf-8")))
    ]
    assert readers == []


@pytest.mark.req("R-M10")
def test_the_environment_gate_finds_each_form() -> None:
    assert _env_reads(ast.parse("import os\na = os.environ\nb = os.getenv('X')\nfrom os import environ\n")) == 3


@pytest.mark.req("R-M10")
def test_deps_hold_values_and_no_path() -> None:
    from typing import get_type_hints

    from pipeline import Deps

    assert [name for name, hint in get_type_hints(Deps).items() if Path in (hint, *getattr(hint, "__args__", ()))] == []


WIRING = SRC / "pipeline" / "wiring.py"
CHAIN_NAMES = frozenset({"fallback_model", "REMOTE_SHARE"})


def _chain_problems(tree: ast.AST) -> list[str]:
    names = sorted({node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and node.id in CHAIN_NAMES})
    handlers = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.ExceptHandler) and isinstance(node.type, ast.Name) and node.type.id == "ExtractFailed"
    ]
    return names + (["more than 2 ExtractFailed handlers"] if len(handlers) > 2 else [])


@pytest.mark.req("R-M9")
def test_one_loop_runs_the_chain_and_the_chain_comes_from_config() -> None:
    assert _chain_problems(ast.parse(WIRING.read_text(encoding="utf-8"))) == []


@pytest.mark.req("R-M9")
def test_the_chain_gate_finds_a_second_branch() -> None:
    code = "x = fallback_model(c, m)\n" + "try:\n    pass\nexcept ExtractFailed:\n    pass\n" * 3
    assert _chain_problems(ast.parse(code)) == ["fallback_model", "more than 2 ExtractFailed handlers"]


READ_CALLS = frozenset({"read_text", "read_bytes"})
MODULE_PARTS = ("config.py", "codes.py")


def _io_reads(tree: ast.AST) -> list[str]:
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "os":
            found += [f"os.{node.attr}"] if node.attr in {"environ", "getenv"} else []
        if isinstance(node, ast.ImportFrom) and node.module == "os":
            found += [f"from os import {a.name}" for a in node.names if a.name in {"environ", "getenv"}]
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
            found.append("open")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in READ_CALLS:
            found.append(node.func.attr)
    return found


def _operation_files(src: Path) -> list[Path]:
    return [
        path
        for name in OPERATIONS
        for path in sorted((src / name).rglob("*.py"))
        if "tests" not in path.relative_to(src).parts
    ]


@pytest.mark.req("R-M10")
def test_the_operation_modules_read_no_environment_and_no_file() -> None:
    hits = {
        str(path.relative_to(SRC)): found
        for path in _operation_files(SRC)
        if (found := _io_reads(ast.parse(path.read_text(encoding="utf-8"))))
    }
    assert _operation_files(SRC)
    assert hits == {}


@pytest.mark.req("R-M10")
def test_the_read_gate_finds_each_form() -> None:
    text = "import os\na = os.environ\nb = os.getenv('X')\nfrom os import environ\n"
    text += "c = open('f')\nd = Path('f').read_text()\ne = p.read_bytes()\nf = p.write_text('x')\n"
    assert sorted(_io_reads(ast.parse(text))) == [
        "from os import environ",
        "open",
        "os.environ",
        "os.getenv",
        "read_bytes",
        "read_text",
    ]


def _missing_parts(src: Path) -> list[str]:
    return [f"{name}: no {part}" for name in OPERATIONS for part in MODULE_PARTS if not (src / name / part).is_file()]


@pytest.mark.req("R-M10")
def test_each_operation_module_owns_its_config_and_its_codes() -> None:
    assert _missing_parts(SRC) == []


@pytest.mark.req("R-M10")
def test_the_parts_gate_finds_a_missing_part(tmp_path: Path) -> None:
    for name in OPERATIONS:
        (tmp_path / name).mkdir()
        (tmp_path / name / "codes.py").write_text("", encoding="utf-8")
    (tmp_path / "secure" / "config.py").write_text("", encoding="utf-8")
    assert _missing_parts(tmp_path) == ["observe: no config.py", "resilience: no config.py"]


THREAD_OWNER = "resilience"


def _thread_imports(tree: ast.AST) -> list[str]:
    found = [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    found += [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module and n.level == 0]
    return sorted(name for name in found if name == "threading" or name.startswith("threading."))


def _thread_users(src: Path) -> list[str]:
    return [
        str(path.relative_to(src))
        for path in sorted(src.rglob("*.py"))
        if path.relative_to(src).parts[0] != THREAD_OWNER
        and "tests" not in path.relative_to(src).parts
        and _thread_imports(ast.parse(path.read_text(encoding="utf-8")))
    ]


@pytest.mark.req("R-M9")
def test_only_resilience_imports_threading() -> None:
    assert _thread_users(SRC) == []


THREAD_FORMS = {"a": "import threading\n", "b": "from threading import Lock\n", "c": "import threading.local\n"}


@pytest.mark.req("R-M9")
def test_the_thread_gate_finds_each_form(tmp_path: Path) -> None:
    for name, text in THREAD_FORMS.items():
        (tmp_path / name).mkdir()
        (tmp_path / name / "x.py").write_text(text, encoding="utf-8")
    (tmp_path / THREAD_OWNER).mkdir()
    (tmp_path / THREAD_OWNER / "x.py").write_text("import threading\n", encoding="utf-8")
    (tmp_path / "a" / "tests").mkdir()
    (tmp_path / "a" / "tests" / "t.py").write_text("import threading\n", encoding="utf-8")
    assert _thread_users(tmp_path) == ["a/x.py", "b/x.py", "c/x.py"]


BOUNDARY_MODULES = ("config", "config.loader", "config.files", "resilience")


@pytest.mark.req("R-M2")
def test_the_rules_package_loads_no_boundary_and_no_operations_module() -> None:
    probe = f"import sys, rules; print(sorted(m for m in {BOUNDARY_MODULES!r} if m in sys.modules))"
    env = {**os.environ, "PYTHONPATH": str(SRC)}
    done = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, env=env, check=True)
    assert done.stdout.strip() == "[]"


@pytest.mark.req("R-M10")
@pytest.mark.parametrize("core", ["rules", "bundle", "validate", "merge", "extract"])
def test_an_import_of_the_core_does_not_load_the_fhir_reader(core: str) -> None:
    probe = f"import sys, {core}; print(sorted(n for n in sys.modules if n == 'fhir' or n == 'bundle.adapter'))"
    done = subprocess.run(
        [sys.executable, "-c", probe],
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "PYTHONPATH": str(SRC)},
    )
    assert done.stdout.strip() == "[]"
