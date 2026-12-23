"""Phase 46 数値の拡充 3 のテスト（#46）。

階乗・素数判定・約数・素因数・各桁・倍数と互いに素の判定・
割合まわりを、字句解析から評価まで通して確認する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 階乗
def test_factorial(capsys):
    out = _run(
        "say factorial(0); say factorial(1); say factorial(5);"
        "say factorial(5.0);",
        capsys,
    )

    assert out == "AURORA: 1\nAURORA: 1\nAURORA: 120\nAURORA: 120\n"


@pytest.mark.parametrize("source", ["factorial(-1)", "factorial(1001)"])
def test_factorial_out_of_range_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="0 から 1000 まで"):
        _run(f"say {source};", capsys)


# 📌 素数判定
def test_is_prime(capsys):
    out = _run(
        "say is_prime(2); say is_prime(97); say is_prime(91);"
        "say is_prime(1); say is_prime(0); say is_prime(-7);"
        "say is_prime(561);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\nAURORA: false\nAURORA: false\n"
        "AURORA: false\n"
    )


def test_is_prime_large(capsys):
    out = _run(
        "say is_prime(2305843009213693951);"
        "say is_prime(2305843009213693953);",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\n"


# 📌 約数と素因数
def test_divisors(capsys):
    out = _run(
        "say divisors(12); say divisors(-12); say divisors(1);"
        "say divisors(13); say divisors(36);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 3, 4, 6, 12]\n"
        "AURORA: [1, 2, 3, 4, 6, 12]\n"
        "AURORA: [1]\n"
        "AURORA: [1, 13]\n"
        "AURORA: [1, 2, 3, 4, 6, 9, 12, 18, 36]\n"
    )


@pytest.mark.parametrize(
    "source", ["divisors(0)", "divisors(1000000000001)"]
)
def test_divisors_out_of_range_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="divisors の値"):
        _run(f"say {source};", capsys)


def test_prime_factors(capsys):
    out = _run(
        "say prime_factors(60); say prime_factors(1);"
        "say prime_factors(97); say prime_factors(64);",
        capsys,
    )

    assert out == (
        "AURORA: [2, 2, 3, 5]\n"
        "AURORA: []\n"
        "AURORA: [97]\n"
        "AURORA: [2, 2, 2, 2, 2, 2]\n"
    )


@pytest.mark.parametrize(
    "source",
    ["prime_factors(0)", "prime_factors(-6)", "prime_factors(1000000000001)"],
)
def test_prime_factors_out_of_range_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="prime_factors の値"):
        _run(f"say {source};", capsys)


# 📌 各桁
def test_digits(capsys):
    out = _run(
        "say digit_sum(407); say digit_sum(-407); say digit_sum(0);"
        "say digit_count(407); say digit_count(-407);"
        "say digit_count(0);",
        capsys,
    )

    assert out == (
        "AURORA: 11\nAURORA: 11\nAURORA: 0\n"
        "AURORA: 3\nAURORA: 3\nAURORA: 1\n"
    )


# 📌 倍数と互いに素
def test_multiple_and_coprime(capsys):
    out = _run(
        "say is_multiple_of(12, 4); say is_multiple_of(12, 5);"
        "say is_multiple_of(0, 5); say is_multiple_of(-12, 4);"
        "say is_coprime(8, 15); say is_coprime(8, 12);"
        "say is_coprime(0, 1); say is_coprime(0, 0);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: true\nAURORA: false\n"
    )


def test_multiple_of_zero_is_error(capsys):
    with pytest.raises(RuntimeError, match="2 つ目に 0 は渡せません"):
        _run("say is_multiple_of(12, 0);", capsys)


# 📌 割合
def test_percent(capsys):
    out = _run(
        "say percent_of(200, 50); say percent_of(200, 300);"
        "say percent_change(80, 100); say percent_change(100, 80);"
        "say percent_change(-100, -50);"
        "say increase_by_percent(1000, 10);"
        "say decrease_by_percent(1000, 10);"
        "say increase_by_percent(1000, -10);",
        capsys,
    )

    assert out == (
        "AURORA: 25.0\nAURORA: 150.0\nAURORA: 25.0\n"
        "AURORA: -20.0\nAURORA: 50.0\nAURORA: 1100.0\n"
        "AURORA: 900.0\nAURORA: 900.0\n"
    )


@pytest.mark.parametrize(
    "source",
    ["percent_of(0, 50)", "percent_change(0, 50)"],
)
def test_percent_zero_base_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="0 は渡せません"):
        _run(f"say {source};", capsys)


# 📌 形の違う入力
@pytest.mark.parametrize(
    "source",
    [
        'factorial("5")',
        "factorial(5.5)",
        "is_prime(true)",
        "divisors([12])",
        'percent_of(200, "50")',
        "percent_change(80)",
        "digit_sum(1, 2)",
    ],
)
def test_wrong_shape_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="line 1:"):
        _run(f"say {source};", capsys)


def test_number_expansion3_error_can_be_rescued(capsys):
    out = _run(
        "try { say percent_of(0, 50); }"
        "rescue problem { say problem; }",
        capsys,
    )

    assert out == "AURORA: line 1: percent_of の全体に 0 は渡せません\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe factorial(n) { serve n + 1; }"
        "say factorial(5);",
        capsys,
    )

    assert out == "AURORA: 6\n"


# 📌 対話モード
def test_repl_number_expansion3_builtins(capsys):
    out = _run_repl(
        ":help\nfactorial(5)\npercent_of(200, 50)\n:quit\n",
        capsys,
    )

    assert "factorial(整数)" in out
    assert "\n120\n" in out
    assert out.rstrip().endswith("25.0")


# 📌 E2E
def test_cli_runs_number_expansion3_program(tmp_path):
    program = tmp_path / "portioning.asl"
    program.write_text(
        "say factorial(5);\n"
        "say divisors(12);\n"
        "say percent_change(80, 100);\n",
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == (
        "AURORA: 120\n"
        "AURORA: [1, 2, 3, 4, 6, 12]\n"
        "AURORA: 25.0\n"
    )
    assert result.stderr == ""
