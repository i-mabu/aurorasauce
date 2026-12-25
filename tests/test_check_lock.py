"""scripts/check_lock.py の一致検査を検証するテスト。"""

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "check_lock", _ROOT / "scripts" / "check_lock.py"
)
assert _spec is not None and _spec.loader is not None
check_lock = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_lock)

_PYPROJECT = b"""
[build-system]
requires = ["setuptools>=83,<100"]

[project]
name = "example"
dependencies = []

[project.optional-dependencies]
dev = ["pytest>=8.0,<10", "pip-audit>=2.7,<3"]
"""


def test_real_lock_matches_pyproject():
    problems = check_lock.check(
        (_ROOT / "pyproject.toml").read_bytes(),
        (_ROOT / "requirements.lock.txt").read_text(encoding="utf-8"),
    )
    assert problems == []


def test_missing_direct_dependency_is_reported():
    lock = "setuptools==84.2.1\npytest==9.2.0\n"
    problems = check_lock.check(_PYPROJECT, lock)
    assert any("pip-audit" in problem for problem in problems)


def test_out_of_range_pin_is_reported():
    lock = "setuptools==84.2.1\npytest==10.0.0\npip-audit==2.10.1\n"
    problems = check_lock.check(_PYPROJECT, lock)
    assert any("pytest" in problem for problem in problems)


def test_unpinned_line_is_reported():
    lock = "setuptools>=83\npytest==9.2.0\npip-audit==2.10.1\n"
    problems = check_lock.check(_PYPROJECT, lock)
    assert problems != []


def test_script_runs_with_cp1252_stdout():
    # 💡 Windowsのcp1252標準出力でも成功メッセージで落ちないこと
    result = subprocess.run(
        [sys.executable, str(_ROOT / "scripts" / "check_lock.py")],
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
    )
    assert result.returncode == 0
    assert "✅" in result.stdout.decode("utf-8")
