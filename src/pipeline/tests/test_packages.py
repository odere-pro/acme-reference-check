import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("S4-repo")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
PACKAGES = [
    "audit",
    "bundle",
    "cli",
    "config",
    "extract",
    "gateway",
    "kernel",
    "merge",
    "observe",
    "pipeline",
    "privacy",
    "rules",
    "validate",
]
PROBE = "import importlib, json, sys; print(json.dumps({n: importlib.import_module(n).__file__ for n in sys.argv[1:]}))"


def test_each_feature_is_a_top_level_package_under_src(tmp_path: Path) -> None:
    env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
    done = subprocess.run(
        [sys.executable, "-c", PROBE, *PACKAGES], capture_output=True, text=True, cwd=tmp_path, env=env, check=False
    )
    assert done.returncode == 0, done.stderr
    files = {name: Path(file).resolve() for name, file in json.loads(done.stdout).items()}
    assert sorted(files) == PACKAGES
    assert {name: file for name, file in files.items() if file != ROOT / "src" / name / "__init__.py"} == {}
