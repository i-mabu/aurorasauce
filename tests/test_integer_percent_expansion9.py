"""Phase 134 整数と割合の拡充 9 のテスト（#134）。

is_hendecagonal_number / is_dodecagonal_number /
is_practical_number（判定）、hendecagonal_number /
dodecagonal_number / pentagonal_pyramidal_number /
jacobsthal_lucas_number / pell_lucas_number（数列）、
ratio_to_parts_per_million / parts_per_million_to_ratio /
percent_to_parts_per_million / parts_per_million_to_percent /
fraction_to_parts_per_million（割合）を確認する。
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


# 📌 十一角数・十二角数・実用数の判定
def test_figurate_and_practical_predicates(capsys):
    out = _run(
        "say is_hendecagonal_number(0);"
        "say is_hendecagonal_number(1);"
        "say is_hendecagonal_number(11);"
        "say is_hendecagonal_number(30);"
        "say is_hendecagonal_number(58);"
        "say is_hendecagonal_number(31);"
        "say is_hendecagonal_number(-30);"
        "say is_dodecagonal_number(0);"
        "say is_dodecagonal_number(1);"
        "say is_dodecagonal_number(12);"
        "say is_dodecagonal_number(33);"
        "say is_dodecagonal_number(64);"
        "say is_dodecagonal_number(34);"
        "say is_dodecagonal_number(-33);"
        "say is_practical_number(1); say is_practical_number(2);"
        "say is_practical_number(4); say is_practical_number(6);"
        "say is_practical_number(12); say is_practical_number(20);"
        "say is_practical_number(3); say is_practical_number(9);"
        "say is_practical_number(10); say is_practical_number(0);"
        "say is_practical_number(-12);",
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
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\nAURORA: false\n"
        "AURORA: false\nAURORA: false\n"
    )
    # 💡 整数値の小数も受け付け、形の違う入力は知らせる。
    assert _run("say is_practical_number(12.0);", capsys) == (
        "AURORA: true\n"
    )
    assert "整数で書いてください" in _error(
        "say is_hendecagonal_number(1.5);"
    )
    assert "数値で書いてください" in _error(
        'say is_dodecagonal_number("33");'
    )
    assert "以下で書いてください" in _error(
        "say is_practical_number(1000000000001);"
    )


# 📌 数列の値と範囲
def test_sequences(capsys):
    out = _run(
        "say hendecagonal_number(0); say hendecagonal_number(1);"
        "say hendecagonal_number(4); say hendecagonal_number(10);"
        "say dodecagonal_number(0); say dodecagonal_number(1);"
        "say dodecagonal_number(4); say dodecagonal_number(10);"
        "say pentagonal_pyramidal_number(0);"
        "say pentagonal_pyramidal_number(1);"
        "say pentagonal_pyramidal_number(4);"
        "say pentagonal_pyramidal_number(10);"
        "say jacobsthal_lucas_number(0);"
        "say jacobsthal_lucas_number(1);"
        "say jacobsthal_lucas_number(5);"
        "say jacobsthal_lucas_number(10);"
        "say pell_lucas_number(0); say pell_lucas_number(1);"
        "say pell_lucas_number(5); say pell_lucas_number(10);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 58\nAURORA: 415\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 64\nAURORA: 460\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 40\nAURORA: 550\n"
        "AURORA: 2\nAURORA: 1\nAURORA: 31\nAURORA: 1025\n"
        "AURORA: 2\nAURORA: 2\nAURORA: 82\nAURORA: 6726\n"
    )
    # 💡 判定と計算が往復する。
    assert _run(
        "say is_hendecagonal_number(hendecagonal_number(100));"
        "say is_dodecagonal_number(dodecagonal_number(100));",
        capsys,
    ) == "AURORA: true\nAURORA: true\n"
    for source in (
        "say hendecagonal_number(1000001);",
        "say dodecagonal_number(-1);",
        "say pentagonal_pyramidal_number(1000001);",
        "say jacobsthal_lucas_number(10001);",
        "say pell_lucas_number(-1);",
    ):
        assert "までで書いてください" in _error(source)


# 📌 比・割合・分数と ppm の変換
def test_parts_per_million_and_fractions(capsys):
    out = _run(
        "say ratio_to_parts_per_million(0.000125);"
        "say ratio_to_parts_per_million(0);"
        "say ratio_to_parts_per_million(-0.00005);"
        "say parts_per_million_to_ratio(125);"
        "say parts_per_million_to_ratio(0);"
        "say parts_per_million_to_ratio(-50);"
        "say percent_to_parts_per_million(0.0125);"
        "say percent_to_parts_per_million(100);"
        "say parts_per_million_to_percent(125);"
        "say parts_per_million_to_percent(1000000);"
        "say fraction_to_parts_per_million(1, 8000);"
        "say fraction_to_parts_per_million(-1, 4);"
        "say fraction_to_parts_per_million(3, 2);",
        capsys,
    )

    assert out == (
        "AURORA: 125.0\nAURORA: 0.0\nAURORA: -50.0\n"
        "AURORA: 0.000125\nAURORA: 0.0\nAURORA: -5e-05\n"
        "AURORA: 125.0\nAURORA: 1000000.0\n"
        "AURORA: 0.0125\nAURORA: 100.0\n"
        "AURORA: 125.0\nAURORA: -250000.0\n"
        "AURORA: 1500000.0\n"
    )
    assert "数値だけです" in _error(
        'say ratio_to_parts_per_million("0.000125");'
    )
    assert "数値だけです" in _error(
        'say percent_to_parts_per_million("0.0125");'
    )
    assert "分母に 0 は渡せません" in _error(
        "say fraction_to_parts_per_million(1, 0);"
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe pell_lucas_number(value) { serve value + 1; }"
        "say pell_lucas_number(4);",
        capsys,
    )

    assert out == "AURORA: 5\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say pell_lucas_number(10001); } rescue problem {"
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
    assert "is_hendecagonal_number" in out
    assert "fraction_to_parts_per_million" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/tallying_up.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 40" in result.stdout
