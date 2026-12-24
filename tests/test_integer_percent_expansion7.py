"""Phase 112 整数と割合の拡充 7 のテスト（#112）。

is_heptagonal_number / is_octagonal_number / is_sphenic_number
（判定）、heptagonal_number / octagonal_number /
tetrahedral_number / lazy_caterer_number / cake_number（数列）、
percent_to_basis_points / basis_points_to_percent /
ratio_to_per_mille / per_mille_to_ratio / per_mille_to_fraction
（割合）を確認する。
"""

import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _error(source: str) -> str:
    with pytest.raises(RuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    return str(caught.value)


# 📌 七角数・八角数・楔数の判定
def test_figurate_and_sphenic_predicates(capsys):
    out = _run(
        "say is_heptagonal_number(0); say is_heptagonal_number(1);"
        "say is_heptagonal_number(7); say is_heptagonal_number(18);"
        "say is_heptagonal_number(34); say is_heptagonal_number(19);"
        "say is_heptagonal_number(-18);"
        "say is_octagonal_number(0); say is_octagonal_number(1);"
        "say is_octagonal_number(8); say is_octagonal_number(21);"
        "say is_octagonal_number(40); say is_octagonal_number(22);"
        "say is_octagonal_number(-21);"
        "say is_sphenic_number(30); say is_sphenic_number(42);"
        "say is_sphenic_number(60); say is_sphenic_number(12);"
        "say is_sphenic_number(1); say is_sphenic_number(0);"
        "say is_sphenic_number(-30);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\nAURORA: false\nAURORA: false\n"
        "AURORA: false\n"
    )
    # 💡 整数値の小数も受け付け、形の違う入力は知らせる。
    assert _run("say is_sphenic_number(30.0);", capsys) == (
        "AURORA: true\n"
    )
    assert "整数で書いてください" in _error(
        "say is_heptagonal_number(1.5);"
    )
    assert "数値で書いてください" in _error(
        'say is_octagonal_number("21");'
    )
    assert "以下で書いてください" in _error(
        "say is_sphenic_number(1000000000001);"
    )


# 📌 数列の値と範囲
def test_sequences(capsys):
    out = _run(
        "say heptagonal_number(0); say heptagonal_number(1);"
        "say heptagonal_number(4); say heptagonal_number(10);"
        "say octagonal_number(0); say octagonal_number(1);"
        "say octagonal_number(4); say octagonal_number(10);"
        "say tetrahedral_number(0); say tetrahedral_number(1);"
        "say tetrahedral_number(4); say tetrahedral_number(10);"
        "say lazy_caterer_number(0); say lazy_caterer_number(1);"
        "say lazy_caterer_number(4); say lazy_caterer_number(10);"
        "say cake_number(0); say cake_number(1);"
        "say cake_number(4); say cake_number(10);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 34\nAURORA: 235\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 40\nAURORA: 280\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 20\nAURORA: 220\n"
        "AURORA: 1\nAURORA: 2\nAURORA: 11\nAURORA: 56\n"
        "AURORA: 1\nAURORA: 2\nAURORA: 15\nAURORA: 176\n"
    )
    # 💡 判定と計算が往復する。
    assert _run(
        "say is_heptagonal_number(heptagonal_number(100));"
        "say is_octagonal_number(octagonal_number(100));",
        capsys,
    ) == "AURORA: true\nAURORA: true\n"
    for source in (
        "say heptagonal_number(1000001);",
        "say octagonal_number(-1);",
        "say tetrahedral_number(1000001);",
        "say lazy_caterer_number(-1);",
        "say cake_number(1000001);",
    ):
        assert "までで書いてください" in _error(source)


# 📌 割合・ベーシスポイント・パーミルの変換
def test_basis_points_and_per_mille(capsys):
    out = _run(
        "say percent_to_basis_points(1.25);"
        "say percent_to_basis_points(0);"
        "say percent_to_basis_points(-0.5);"
        "say basis_points_to_percent(125);"
        "say basis_points_to_percent(0);"
        "say basis_points_to_percent(-50);"
        "say ratio_to_per_mille(0.125);"
        "say ratio_to_per_mille(1);"
        "say per_mille_to_ratio(125);"
        "say per_mille_to_ratio(1000);"
        "say per_mille_to_fraction(125);"
        "say per_mille_to_fraction(0);"
        "say per_mille_to_fraction(-250);"
        "say per_mille_to_fraction(12.5);",
        capsys,
    )

    assert out == (
        "AURORA: 125.0\nAURORA: 0.0\nAURORA: -50.0\n"
        "AURORA: 1.25\nAURORA: 0.0\nAURORA: -0.5\n"
        "AURORA: 125.0\nAURORA: 1000.0\n"
        "AURORA: 0.125\nAURORA: 1.0\n"
        "AURORA: [1, 8]\nAURORA: [0, 1]\n"
        "AURORA: [-1, 4]\nAURORA: [1, 80]\n"
    )
    assert "数値だけです" in _error(
        'say percent_to_basis_points("1.25");'
    )
    assert "数値だけです" in _error(
        'say per_mille_to_fraction("125");'
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe cake_number(value) { serve value + 1; }"
        "say cake_number(4);",
        capsys,
    )

    assert out == "AURORA: 5\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say cake_number(1000001); } rescue problem {"
        ' say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_repl_help(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "is_heptagonal_number" in out
    assert "per_mille_to_fraction" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/slicing.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 15" in result.stdout
