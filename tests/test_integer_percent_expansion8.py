"""Phase 123 整数と割合の拡充 8 のテスト（#123）。

is_nonagonal_number / is_decagonal_number / is_semiprime_number
（判定）、nonagonal_number / decagonal_number /
square_pyramidal_number / jacobsthal_number / pell_number（数列）、
ratio_to_basis_points / basis_points_to_ratio /
basis_points_to_fraction / fraction_to_per_mille /
fraction_to_basis_points（割合）を確認する。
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


# 📌 九角数・十角数・半素数の判定
def test_figurate_and_semiprime_predicates(capsys):
    out = _run(
        "say is_nonagonal_number(0); say is_nonagonal_number(1);"
        "say is_nonagonal_number(9); say is_nonagonal_number(24);"
        "say is_nonagonal_number(46); say is_nonagonal_number(25);"
        "say is_nonagonal_number(-24);"
        "say is_decagonal_number(0); say is_decagonal_number(1);"
        "say is_decagonal_number(10); say is_decagonal_number(27);"
        "say is_decagonal_number(52); say is_decagonal_number(28);"
        "say is_decagonal_number(-27);"
        "say is_semiprime_number(4); say is_semiprime_number(6);"
        "say is_semiprime_number(9); say is_semiprime_number(49);"
        "say is_semiprime_number(8); say is_semiprime_number(30);"
        "say is_semiprime_number(7); say is_semiprime_number(1);"
        "say is_semiprime_number(0); say is_semiprime_number(-6);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: false\nAURORA: false\nAURORA: false\n"
        "AURORA: false\n"
    )
    # 💡 整数値の小数も受け付け、形の違う入力は知らせる。
    assert _run("say is_semiprime_number(6.0);", capsys) == (
        "AURORA: true\n"
    )
    assert "整数で書いてください" in _error(
        "say is_nonagonal_number(1.5);"
    )
    assert "数値で書いてください" in _error(
        'say is_decagonal_number("27");'
    )
    assert "以下で書いてください" in _error(
        "say is_semiprime_number(1000000000001);"
    )


# 📌 数列の値と範囲
def test_sequences(capsys):
    out = _run(
        "say nonagonal_number(0); say nonagonal_number(1);"
        "say nonagonal_number(4); say nonagonal_number(10);"
        "say decagonal_number(0); say decagonal_number(1);"
        "say decagonal_number(4); say decagonal_number(10);"
        "say square_pyramidal_number(0);"
        "say square_pyramidal_number(1);"
        "say square_pyramidal_number(4);"
        "say square_pyramidal_number(10);"
        "say jacobsthal_number(0); say jacobsthal_number(1);"
        "say jacobsthal_number(5); say jacobsthal_number(10);"
        "say pell_number(0); say pell_number(1);"
        "say pell_number(5); say pell_number(10);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 46\nAURORA: 325\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 52\nAURORA: 370\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 30\nAURORA: 385\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 11\nAURORA: 341\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 29\nAURORA: 2378\n"
    )
    # 💡 判定と計算が往復する。
    assert _run(
        "say is_nonagonal_number(nonagonal_number(100));"
        "say is_decagonal_number(decagonal_number(100));",
        capsys,
    ) == "AURORA: true\nAURORA: true\n"
    for source in (
        "say nonagonal_number(1000001);",
        "say decagonal_number(-1);",
        "say square_pyramidal_number(1000001);",
        "say jacobsthal_number(10001);",
        "say pell_number(-1);",
    ):
        assert "までで書いてください" in _error(source)


# 📌 比・ベーシスポイント・分数の変換
def test_basis_points_and_fractions(capsys):
    out = _run(
        "say ratio_to_basis_points(0.0125);"
        "say ratio_to_basis_points(0);"
        "say ratio_to_basis_points(-0.005);"
        "say basis_points_to_ratio(125);"
        "say basis_points_to_ratio(0);"
        "say basis_points_to_ratio(-50);"
        "say basis_points_to_fraction(125);"
        "say basis_points_to_fraction(0);"
        "say basis_points_to_fraction(-250);"
        "say basis_points_to_fraction(12.5);"
        "say fraction_to_per_mille(1, 8);"
        "say fraction_to_per_mille(-1, 4);"
        "say fraction_to_basis_points(1, 8);"
        "say fraction_to_basis_points(3, 2);",
        capsys,
    )

    assert out == (
        "AURORA: 125.0\nAURORA: 0.0\nAURORA: -50.0\n"
        "AURORA: 0.0125\nAURORA: 0.0\nAURORA: -0.005\n"
        "AURORA: [1, 80]\nAURORA: [0, 1]\n"
        "AURORA: [-1, 40]\nAURORA: [1, 800]\n"
        "AURORA: 125.0\nAURORA: -250.0\n"
        "AURORA: 1250.0\nAURORA: 15000.0\n"
    )
    assert "数値だけです" in _error(
        'say ratio_to_basis_points("0.0125");'
    )
    assert "数値だけです" in _error(
        'say basis_points_to_fraction("125");'
    )
    assert "分母に 0 は渡せません" in _error(
        "say fraction_to_per_mille(1, 0);"
    )
    assert "分母に 0 は渡せません" in _error(
        "say fraction_to_basis_points(1, 0);"
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe pell_number(value) { serve value + 1; }"
        "say pell_number(4);",
        capsys,
    )

    assert out == "AURORA: 5\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say pell_number(10001); } rescue problem {"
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
    assert "is_nonagonal_number" in out
    assert "fraction_to_basis_points" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/figuring.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 30" in result.stdout
