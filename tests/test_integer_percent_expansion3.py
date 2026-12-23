"""Phase 68 整数と割合の拡充 3 のテスト（#68）。

is_triangular_number / triangular_number（三角数）、
combinations / permutations（組み合わせと順列）、totient /
divisor_count / divisor_sum / is_perfect_number（約数まわり）、
digital_root / reverse_digits / is_palindrome_number（桁）、
fraction_to_percent / percent_difference（割合）を確認する。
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


# 📌 三角数の判定と計算
def test_triangular_number(capsys):
    out = _run(
        "say is_triangular_number(10); say is_triangular_number(11);"
        "say is_triangular_number(0); say is_triangular_number(-3);"
        "say triangular_number(10); say triangular_number(0);"
        "say triangular_number(1);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\nAURORA: false\n"
        "AURORA: 55\nAURORA: 0\nAURORA: 1\n"
    )


def test_triangular_number_large(capsys):
    out = _run(
        "say is_triangular_number(500000500000);"
        "say is_triangular_number(500000500001);",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\n"


def test_triangular_number_errors():
    assert "0 から 1000000 まで" in _error(
        "say triangular_number(-1);"
    )
    assert "0 から 1000000 まで" in _error(
        "say triangular_number(1000001);"
    )
    assert "整数で書いてください" in _error(
        "say triangular_number(1.5);"
    )


# 📌 組み合わせと順列
def test_combinations_and_permutations(capsys):
    out = _run(
        "say combinations(10, 3); say permutations(10, 3);"
        "say combinations(5, 0); say combinations(5, 5);"
        "say permutations(5, 0); say combinations(0, 0);",
        capsys,
    )

    assert out == (
        "AURORA: 120\nAURORA: 720\nAURORA: 1\nAURORA: 1\n"
        "AURORA: 1\nAURORA: 1\n"
    )


def test_combinations_and_permutations_errors():
    assert "選ぶ個数を 0 から全体まで" in _error(
        "say combinations(3, 5);"
    )
    assert "全体を 0 から 1000 まで" in _error(
        "say permutations(1001, 1);"
    )
    assert "全体を 0 から 1000 まで" in _error(
        "say combinations(-1, 0);"
    )


# 📌 互いに素な数の個数と約数まわり
def test_totient_and_divisors(capsys):
    out = _run(
        "say totient(10); say totient(1); say totient(7);"
        "say divisor_count(12); say divisor_count(-12);"
        "say divisor_count(1); say divisor_sum(12);"
        "say divisor_sum(-12); say divisor_sum(1);",
        capsys,
    )

    assert out == (
        "AURORA: 4\nAURORA: 1\nAURORA: 6\n"
        "AURORA: 6\nAURORA: 6\nAURORA: 1\n"
        "AURORA: 28\nAURORA: 28\nAURORA: 1\n"
    )


def test_is_perfect_number(capsys):
    out = _run(
        "say is_perfect_number(6); say is_perfect_number(28);"
        "say is_perfect_number(12); say is_perfect_number(0);"
        "say is_perfect_number(-6);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\nAURORA: false\n"
    )


def test_totient_and_divisor_errors():
    assert "totient の値は 1 から" in _error("say totient(0);")
    assert "0 でない" in _error("say divisor_count(0);")
    assert "0 でない" in _error("say divisor_sum(0);")
    assert "1000000000000 以下" in _error(
        "say is_perfect_number(1000000000001);"
    )


# 📌 桁の和の繰り返し・桁の逆転・回文数
def test_digit_builtins(capsys):
    out = _run(
        "say digital_root(9875); say digital_root(0);"
        "say digital_root(-19); say reverse_digits(1200);"
        "say reverse_digits(-123); say reverse_digits(0);"
        "say is_palindrome_number(1221);"
        "say is_palindrome_number(123);"
        "say is_palindrome_number(0);"
        "say is_palindrome_number(-121);",
        capsys,
    )

    assert out == (
        "AURORA: 2\nAURORA: 0\nAURORA: 1\n"
        "AURORA: 21\nAURORA: -321\nAURORA: 0\n"
        "AURORA: true\nAURORA: false\n"
        "AURORA: true\nAURORA: false\n"
    )


# 📌 分数から割合への変換と割合の差
def test_fraction_to_percent(capsys):
    out = _run(
        "say fraction_to_percent(1, 8);"
        "say fraction_to_percent(3, 4);"
        "say fraction_to_percent(-1, 2);",
        capsys,
    )

    assert out == "AURORA: 12.5\nAURORA: 75.0\nAURORA: -50.0\n"


def test_percent_difference(capsys):
    out = _run(
        "say percent_difference(100, 80);"
        "say percent_difference(80, 100);"
        "say percent_difference(50, 50);"
        "say percent_difference(0, 0);",
        capsys,
    )

    assert out == (
        "AURORA: 22.22222222222222\n"
        "AURORA: 22.22222222222222\n"
        "AURORA: 0.0\nAURORA: 0.0\n"
    )


def test_percent_errors():
    assert "分母に 0 は渡せません" in _error(
        "say fraction_to_percent(1, 0);"
    )
    assert "渡せるのは数値だけです" in _error(
        'say percent_difference("a", 1);'
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe totient(value) { serve value + 1; }"
        "say totient(10);",
        capsys,
    )

    assert out == "AURORA: 11\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say combinations(3, 5); } rescue problem {"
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
    assert "is_triangular_number" in out
    assert "percent_difference" in out


def test_example_runs():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/tallying.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 22.22222222222222" in result.stdout
