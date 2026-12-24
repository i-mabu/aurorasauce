"""Phase 101 整数と割合の拡充 6 のテスト（#101）。

is_pentagonal_number / is_hexagonal_number / is_pronic_number
（判定）、pentagonal_number / hexagonal_number / lucas_number /
bell_number / derangement_count（数列）、subtract_fractions /
divide_fractions / compare_fractions / percent_to_per_mille /
per_mille_to_percent（割合と分数）を確認する。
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


# 📌 五角数・六角数・連続する 2 整数の積の判定
def test_figurate_predicates(capsys):
    out = _run(
        "say is_pentagonal_number(0); say is_pentagonal_number(1);"
        "say is_pentagonal_number(5); say is_pentagonal_number(12);"
        "say is_pentagonal_number(22); say is_pentagonal_number(13);"
        "say is_pentagonal_number(-12);"
        "say is_hexagonal_number(0); say is_hexagonal_number(1);"
        "say is_hexagonal_number(6); say is_hexagonal_number(15);"
        "say is_hexagonal_number(28); say is_hexagonal_number(12);"
        "say is_hexagonal_number(-15);"
        "say is_pronic_number(0); say is_pronic_number(2);"
        "say is_pronic_number(20); say is_pronic_number(21);"
        "say is_pronic_number(-20);",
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
        "AURORA: false\nAURORA: false\n"
    )
    # 💡 整数値の小数も受け付け、形の違う入力は知らせる。
    assert _run("say is_pronic_number(20.0);", capsys) == (
        "AURORA: true\n"
    )
    assert "整数で書いてください" in _error(
        "say is_pentagonal_number(1.5);"
    )
    assert "数値で書いてください" in _error(
        'say is_hexagonal_number("15");'
    )


# 📌 数列の値と範囲
def test_sequences(capsys):
    out = _run(
        "say pentagonal_number(0); say pentagonal_number(1);"
        "say pentagonal_number(4); say pentagonal_number(10);"
        "say hexagonal_number(0); say hexagonal_number(1);"
        "say hexagonal_number(4); say hexagonal_number(10);"
        "say lucas_number(0); say lucas_number(1);"
        "say lucas_number(10);"
        "say bell_number(0); say bell_number(1);"
        "say bell_number(5); say bell_number(10);"
        "say derangement_count(0); say derangement_count(1);"
        "say derangement_count(4); say derangement_count(5);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 22\nAURORA: 145\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 28\nAURORA: 190\n"
        "AURORA: 2\nAURORA: 1\nAURORA: 123\n"
        "AURORA: 1\nAURORA: 1\nAURORA: 52\nAURORA: 115975\n"
        "AURORA: 1\nAURORA: 0\nAURORA: 9\nAURORA: 44\n"
    )
    # 💡 判定と計算が往復する。
    assert _run(
        "say is_pentagonal_number(pentagonal_number(100));"
        "say is_hexagonal_number(hexagonal_number(100));",
        capsys,
    ) == "AURORA: true\nAURORA: true\n"
    for source in (
        "say pentagonal_number(1000001);",
        "say hexagonal_number(-1);",
        "say lucas_number(10001);",
        "say bell_number(201);",
        "say derangement_count(1001);",
    ):
        assert "までで書いてください" in _error(source)


# 📌 分数の差・商・比較
def test_fraction_arithmetic(capsys):
    out = _run(
        "say subtract_fractions(1, 2, 1, 3);"
        "say subtract_fractions(1, 3, 1, 2);"
        "say subtract_fractions(1, 2, 1, 2);"
        "say subtract_fractions(-1, 2, 1, -3);"
        "say divide_fractions(1, 2, 3, 4);"
        "say divide_fractions(-1, 2, 3, -4);"
        "say divide_fractions(0, 5, 7, 9);"
        "say compare_fractions(1, 3, 1, 2);"
        "say compare_fractions(2, 4, 1, 2);"
        "say compare_fractions(3, 4, 1, 2);"
        "say compare_fractions(1, -2, 1, 3);"
        "say compare_fractions(-1, 2, -1, 3);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 6]\nAURORA: [-1, 6]\nAURORA: [0, 1]\n"
        "AURORA: [-1, 6]\n"
        "AURORA: [2, 3]\nAURORA: [2, 3]\nAURORA: [0, 1]\n"
        "AURORA: -1\nAURORA: 0\nAURORA: 1\n"
        "AURORA: -1\nAURORA: -1\n"
    )
    assert "分母に 0 は渡せません" in _error(
        "say subtract_fractions(1, 0, 1, 2);"
    )
    assert "分母に 0 は渡せません" in _error(
        "say compare_fractions(1, 2, 1, 0);"
    )
    assert "分子に 0 は渡せません" in _error(
        "say divide_fractions(1, 2, 0, 3);"
    )
    assert "整数で書いてください" in _error(
        "say divide_fractions(1.5, 2, 1, 2);"
    )


# 📌 割合とパーミルの変換
def test_per_mille(capsys):
    out = _run(
        "say percent_to_per_mille(12.5);"
        "say percent_to_per_mille(0);"
        "say percent_to_per_mille(-2.5);"
        "say per_mille_to_percent(125);"
        "say per_mille_to_percent(0);"
        "say per_mille_to_percent(-25);",
        capsys,
    )

    assert out == (
        "AURORA: 125.0\nAURORA: 0.0\nAURORA: -25.0\n"
        "AURORA: 12.5\nAURORA: 0.0\nAURORA: -2.5\n"
    )
    assert "数値だけです" in _error(
        'say percent_to_per_mille("12.5");'
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe lucas_number(value) { serve value + 1; }"
        "say lucas_number(10);",
        capsys,
    )

    assert out == "AURORA: 11\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say bell_number(201); } rescue problem {"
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
    assert "is_pentagonal_number" in out
    assert "per_mille_to_percent" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/figurate.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 52" in result.stdout
