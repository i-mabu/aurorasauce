"""Phase 90 整数と割合の拡充 5 のテスト（#90）。

is_fibonacci_number / is_harshad_number / is_armstrong_number /
is_squarefree（判定）、fibonacci_number / catalan_number /
double_factorial / primorial / partition_count（計算）、
ratio_to_percent / percent_of_percent / add_fractions /
multiply_fractions（割合と分数）を確認する。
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


# 📌 フィボナッチ数・ハーシャッド数・アームストロング数
def test_number_predicates(capsys):
    out = _run(
        "say is_fibonacci_number(0); say is_fibonacci_number(1);"
        "say is_fibonacci_number(13); say is_fibonacci_number(14);"
        "say is_fibonacci_number(-13);"
        "say is_harshad_number(18); say is_harshad_number(19);"
        "say is_harshad_number(0); say is_harshad_number(-18);"
        "say is_armstrong_number(153); say is_armstrong_number(154);"
        "say is_armstrong_number(9); say is_armstrong_number(0);"
        "say is_armstrong_number(-153);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\n"
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: false\n"
    )


def test_squarefree(capsys):
    out = _run(
        "say is_squarefree(1); say is_squarefree(30);"
        "say is_squarefree(12); say is_squarefree(4);"
        "say is_squarefree(0); say is_squarefree(-30);"
        "say is_squarefree(-12);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\nAURORA: false\nAURORA: true\n"
        "AURORA: false\n"
    )
    assert "1000000000000 以下" in _error(
        "say is_squarefree(1000000000001);"
    )


# 📌 数列の値
def test_sequence_values(capsys):
    out = _run(
        "say fibonacci_number(0); say fibonacci_number(1);"
        "say fibonacci_number(10); say fibonacci_number(20.0);"
        "say catalan_number(0); say catalan_number(5);"
        "say double_factorial(0); say double_factorial(1);"
        "say double_factorial(9); say double_factorial(10);"
        "say primorial(0); say primorial(2); say primorial(7);"
        "say partition_count(0); say partition_count(5);"
        "say partition_count(10);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 55\nAURORA: 6765\n"
        "AURORA: 1\nAURORA: 42\n"
        "AURORA: 1\nAURORA: 1\nAURORA: 945\nAURORA: 3840\n"
        "AURORA: 1\nAURORA: 2\nAURORA: 210\n"
        "AURORA: 1\nAURORA: 7\nAURORA: 42\n"
    )


def test_sequence_limits():
    assert "0 から 10000 まで" in _error(
        "say fibonacci_number(10001);"
    )
    assert "0 から 1000 まで" in _error("say catalan_number(-1);")
    assert "0 から 1000 まで" in _error(
        "say double_factorial(1001);"
    )
    assert "0 から 100 まで" in _error("say primorial(101);")
    assert "0 から 500 まで" in _error("say partition_count(501);")
    assert "整数で書いてください" in _error(
        "say fibonacci_number(1.5);"
    )
    assert "数値で書いてください" in _error(
        'say fibonacci_number("a");'
    )


# 📌 比から割合へ・割合の割合
def test_ratio_and_percent(capsys):
    out = _run(
        "say ratio_to_percent(0.125); say ratio_to_percent(1);"
        "say ratio_to_percent(0);"
        "say percent_of_percent(50, 20);"
        "say percent_of_percent(200, 50);",
        capsys,
    )

    assert out == (
        "AURORA: 12.5\nAURORA: 100.0\nAURORA: 0.0\n"
        "AURORA: 10.0\nAURORA: 100.0\n"
    )
    assert "渡せるのは数値だけです" in _error(
        'say ratio_to_percent("a");'
    )
    assert "渡せるのは数値だけです" in _error(
        'say percent_of_percent(50, "a");'
    )


# 📌 分数の和と積（約分し、分母は正にそろえる）
def test_fraction_arithmetic(capsys):
    out = _run(
        "say add_fractions(1, 3, 1, 6);"
        "say add_fractions(1, -2, 1, 2);"
        "say add_fractions(-1, 2, -1, 3);"
        "say multiply_fractions(2, 3, 3, 4);"
        "say multiply_fractions(-2, 3, 3, -4);"
        "say multiply_fractions(0, 5, 7, 9);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2]\nAURORA: [0, 1]\nAURORA: [-5, 6]\n"
        "AURORA: [1, 2]\nAURORA: [1, 2]\nAURORA: [0, 1]\n"
    )
    assert "分母に 0 は渡せません" in _error(
        "say add_fractions(1, 0, 1, 2);"
    )
    assert "分母に 0 は渡せません" in _error(
        "say multiply_fractions(1, 2, 1, 0);"
    )
    assert "整数で書いてください" in _error(
        "say add_fractions(1.5, 2, 1, 2);"
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe fibonacci_number(value) { serve value + 1; }"
        "say fibonacci_number(10);",
        capsys,
    )

    assert out == "AURORA: 11\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say partition_count(501); } rescue problem {"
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
    assert "is_fibonacci_number" in out
    assert "multiply_fractions" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/sequences.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 945" in result.stdout
