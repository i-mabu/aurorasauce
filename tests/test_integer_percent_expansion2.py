"""Phase 57 整数と割合の拡充 2 のテスト（#57）。

is_perfect_square / is_perfect_cube / integer_sqrt（整数の性質）、
next_prime / prev_prime / prime_count（素数）、to_base / from_base /
digits_of / from_digits（進数）、simplify_fraction /
percent_to_fraction / compound_percent（割合）を確認する。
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


# 📌 平方数・立方数と整数の平方根
def test_perfect_square_and_cube(capsys):
    out = _run(
        "say is_perfect_square(144); say is_perfect_square(145);"
        "say is_perfect_square(0); say is_perfect_square(-4);"
        "say is_perfect_cube(27); say is_perfect_cube(-27);"
        "say is_perfect_cube(28); say is_perfect_cube(0);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\nAURORA: false\n"
        "AURORA: true\nAURORA: true\nAURORA: false\nAURORA: true\n"
    )


def test_perfect_cube_large(capsys):
    out = _run(
        "say is_perfect_cube(1000000000000000000);"
        "say is_perfect_square(1000000000000000000);",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: true\n"


def test_integer_sqrt(capsys):
    out = _run(
        "say integer_sqrt(17); say integer_sqrt(16);"
        "say integer_sqrt(0); say integer_sqrt(2.0);",
        capsys,
    )

    assert out == "AURORA: 4\nAURORA: 4\nAURORA: 0\nAURORA: 1\n"


def test_integer_sqrt_negative_is_error():
    assert "integer_sqrt の値は 0 以上" in _error("say integer_sqrt(-1);")


# 📌 次・前の素数と素数の個数
def test_next_and_prev_prime(capsys):
    out = _run(
        "say next_prime(100); say next_prime(97); say next_prime(1);"
        "say prev_prime(100); say prev_prime(97); say prev_prime(3);",
        capsys,
    )

    assert out == (
        "AURORA: 101\nAURORA: 101\nAURORA: 2\n"
        "AURORA: 97\nAURORA: 89\nAURORA: 2\n"
    )


def test_prev_prime_none(capsys):
    out = _run("say prev_prime(2); say prev_prime(-5);", capsys)

    assert out == "AURORA: None\nAURORA: None\n"


def test_prime_count(capsys):
    out = _run(
        "say prime_count(100); say prime_count(10);"
        "say prime_count(1); say prime_count(0);",
        capsys,
    )

    assert out == "AURORA: 25\nAURORA: 4\nAURORA: 0\nAURORA: 0\n"


def test_prime_range_errors():
    assert "next_prime の値は" in _error("say next_prime(1000000000001);")
    assert "prev_prime の値は" in _error("say prev_prime(1000000000001);")
    assert "prime_count の値は" in _error("say prime_count(10000001);")
    assert "prime_count の値は" in _error("say prime_count(-1);")


# 📌 進数の変換
def test_to_base(capsys):
    out = _run(
        'say to_base(255, 16); say to_base(10, 2); say to_base(0, 8);'
        'say to_base(-255, 16); say to_base(35, 36);',
        capsys,
    )

    assert out == (
        "AURORA: ff\nAURORA: 1010\nAURORA: 0\n"
        "AURORA: -ff\nAURORA: z\n"
    )


def test_from_base(capsys):
    out = _run(
        'say from_base("ff", 16); say from_base("FF", 16);'
        'say from_base("1010", 2); say from_base("-ff", 16);'
        'say from_base("+z", 36); say from_base("0", 8);',
        capsys,
    )

    assert out == (
        "AURORA: 255\nAURORA: 255\nAURORA: 10\n"
        "AURORA: -255\nAURORA: 35\nAURORA: 0\n"
    )


def test_base_round_trip(capsys):
    out = _run(
        "say from_base(to_base(123456, 29), 29);"
        "say to_base(from_base(\"xyz\", 36), 36);",
        capsys,
    )

    assert out == "AURORA: 123456\nAURORA: xyz\n"


def test_base_errors():
    assert "進数は 2 から 36" in _error("say to_base(10, 1);")
    assert "進数は 2 から 36" in _error("say to_base(10, 37);")
    assert "使えない文字" in _error('say from_base("2", 2);')
    assert "使えない文字" in _error('say from_base("0x10", 16);')
    assert "使えない文字" in _error('say from_base("1 0", 10);')
    assert "1 文字から" in _error('say from_base("", 10);')
    assert "文字列だけ" in _error("say from_base(255, 16);")


# 📌 桁のリストとの往復
def test_digits_of(capsys):
    out = _run(
        "say digits_of(2026); say digits_of(0); say digits_of(-123);"
        "say digits_of(255, 16); say digits_of(10, 2);",
        capsys,
    )

    assert out == (
        "AURORA: [2, 0, 2, 6]\nAURORA: [0]\nAURORA: [1, 2, 3]\n"
        "AURORA: [15, 15]\nAURORA: [1, 0, 1, 0]\n"
    )


def test_from_digits(capsys):
    out = _run(
        "say from_digits([2, 0, 2, 6]); say from_digits([0]);"
        "say from_digits([15, 15], 16); say from_digits([1, 0], 2);",
        capsys,
    )

    assert out == (
        "AURORA: 2026\nAURORA: 0\nAURORA: 255\nAURORA: 2\n"
    )


def test_digits_errors():
    assert "空にできません" in _error("say from_digits([]);")
    assert "0 から 9 まで" in _error("say from_digits([1, 10]);")
    assert "0 から 1 まで" in _error("say from_digits([2], 2);")
    assert "リストだけ" in _error("say from_digits(123);")
    assert "進数は 2 から 36" in _error("say digits_of(10, 1);")


# 📌 分数と割合
def test_simplify_fraction(capsys):
    out = _run(
        "say simplify_fraction(18, 24); say simplify_fraction(6, -8);"
        "say simplify_fraction(-6, -8); say simplify_fraction(0, 5);"
        "say simplify_fraction(7, 1);",
        capsys,
    )

    assert out == (
        "AURORA: [3, 4]\nAURORA: [-3, 4]\nAURORA: [3, 4]\n"
        "AURORA: [0, 1]\nAURORA: [7, 1]\n"
    )


def test_simplify_fraction_zero_denominator():
    assert "分母に 0 は渡せません" in _error(
        "say simplify_fraction(1, 0);"
    )


def test_percent_to_fraction(capsys):
    out = _run(
        "say percent_to_fraction(12.5); say percent_to_fraction(50);"
        "say percent_to_fraction(0); say percent_to_fraction(150);"
        "say percent_to_fraction(-25);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 8]\nAURORA: [1, 2]\nAURORA: [0, 1]\n"
        "AURORA: [3, 2]\nAURORA: [-1, 4]\n"
    )


def test_compound_percent(capsys):
    out = _run(
        "say compound_percent(10000, 5, 2);"
        "say compound_percent(100, -10, 2);"
        "say compound_percent(100, 5, 0);",
        capsys,
    )

    assert out == "AURORA: 11025.0\nAURORA: 81.0\nAURORA: 100.0\n"


def test_compound_percent_errors():
    assert "回数は 0 から" in _error("say compound_percent(100, 5, -1);")
    assert "回数は 0 から" in _error(
        "say compound_percent(100, 5, 100001);"
    )
    assert "計算結果が大きすぎます" in _error(
        "say compound_percent(100, 1000, 100000);"
    )


# 📌 共通の決まり（型・引数の個数・同名レシピ優先）
def test_type_errors():
    assert "整数で書いてください" in _error("say is_prime(2.5);")
    assert "整数で書いてください" in _error(
        "say is_perfect_square(2.5);"
    )
    assert "数値で書いてください" in _error('say integer_sqrt("9");')
    assert "数値だけです" in _error("say percent_to_fraction(true);")


def test_arity_errors():
    assert "引数" in _error("say integer_sqrt();")
    assert "引数" in _error("say to_base(255);")
    assert "引数" in _error("say digits_of(1, 10, 10);")


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe integer_sqrt(value) { serve 99; }"
        "say integer_sqrt(16);",
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_try_rescue(capsys):
    out = _run(
        'try { say from_base("2", 2); } rescue problem {'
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
    assert "integer_sqrt" in out
    assert "compound_percent" in out


def test_example_runs():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/reckoning.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 11025.0" in result.stdout
