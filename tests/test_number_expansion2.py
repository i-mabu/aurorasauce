"""Phase 35 数値の拡充 2 のテスト（#35）。

切り捨て除算・符号・範囲への収めと確認・線形補間と範囲の変換・
最大公約数と最小公倍数・偶奇・桁数を指定した丸めを、字句解析
から評価まで通して確認する。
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


# 📌 切り捨て除算
def test_divide_trunc_rounds_toward_zero(capsys):
    out = _run(
        "say divide_trunc(7, 2); say divide_trunc(-7, 2);"
        "say divide_trunc(7, -2); say divide_trunc(-7, -2);"
        "say divide_trunc(7.5, 2); say divide_trunc(-7.5, 2);",
        capsys,
    )

    assert out == (
        "AURORA: 3\nAURORA: -3\n"
        "AURORA: -3\nAURORA: 3\n"
        "AURORA: 3\nAURORA: -3\n"
    )


def test_divide_trunc_by_zero_is_error(capsys):
    with pytest.raises(RuntimeError, match="0 で割ることはできません"):
        _run("say divide_trunc(7, 0);", capsys)


def test_divide_trunc_huge_integer_is_exact(capsys):
    out = _run(
        "say divide_trunc(power(10, 30) + 7, 10);",
        capsys,
    )

    assert out == "AURORA: 100000000000000000000000000000\n"


# 📌 符号
def test_sign(capsys):
    out = _run(
        "say sign(3); say sign(-2.5); say sign(0); say sign(0.0);",
        capsys,
    )

    assert out == "AURORA: 1\nAURORA: -1\nAURORA: 0\nAURORA: 0\n"


# 📌 範囲への収めと確認
def test_clamp(capsys):
    out = _run(
        "say clamp(5, 0, 10); say clamp(-1, 0, 10);"
        "say clamp(12, 0, 10); say clamp(2.5, 3, 4);"
        "say clamp(5, 5, 5);",
        capsys,
    )

    assert out == (
        "AURORA: 5\nAURORA: 0\n"
        "AURORA: 10\nAURORA: 3\n"
        "AURORA: 5\n"
    )


def test_between_is_inclusive(capsys):
    out = _run(
        "say between(0, 0, 10); say between(10, 0, 10);"
        "say between(-0.1, 0, 10); say between(10.1, 0, 10);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\n"
    )


@pytest.mark.parametrize("name", ["clamp", "between"])
def test_reversed_range_is_error(name, capsys):
    with pytest.raises(
        RuntimeError,
        match=f"{name} の下限は上限以下で書いてください",
    ):
        _run(f"say {name}(5, 10, 0);", capsys)


# 📌 線形補間と範囲の変換
def test_lerp(capsys):
    out = _run(
        "say lerp(10, 20, 0); say lerp(10, 20, 1);"
        "say lerp(10, 20, 0.25); say lerp(20, 10, 0.5);",
        capsys,
    )

    assert out == (
        "AURORA: 10.0\nAURORA: 20.0\n"
        "AURORA: 12.5\nAURORA: 15.0\n"
    )


def test_lerp_extrapolates_outside_the_range(capsys):
    out = _run(
        "say lerp(10, 20, 2); say lerp(10, 20, -0.5);",
        capsys,
    )

    assert out == "AURORA: 30.0\nAURORA: 5.0\n"


def test_inverse_lerp(capsys):
    out = _run(
        "say inverse_lerp(10, 20, 10);"
        "say inverse_lerp(10, 20, 15);"
        "say inverse_lerp(10, 20, 25);"
        "say inverse_lerp(20, 10, 15);",
        capsys,
    )

    assert out == (
        "AURORA: 0.0\nAURORA: 0.5\n"
        "AURORA: 1.5\nAURORA: 0.5\n"
    )


def test_inverse_lerp_with_same_start_and_end_is_error(capsys):
    with pytest.raises(
        RuntimeError,
        match="inverse_lerp の開始と終了は違う数値で書いてください",
    ):
        _run("say inverse_lerp(10, 10, 10);", capsys)


def test_map_range(capsys):
    out = _run(
        "say map_range(15, 10, 20, 0, 100);"
        "say map_range(10, 10, 20, 0, 100);"
        "say map_range(25, 10, 20, 0, 100);"
        "say map_range(15, 10, 20, 100, 0);",
        capsys,
    )

    assert out == (
        "AURORA: 50.0\nAURORA: 0.0\n"
        "AURORA: 150.0\nAURORA: 50.0\n"
    )


def test_map_range_with_empty_input_range_is_error(capsys):
    with pytest.raises(
        RuntimeError,
        match="map_range の変換前の下限と上限は違う数値で書いてください",
    ):
        _run("say map_range(15, 10, 10, 0, 100);", capsys)


def test_interpolation_overflow_is_error(capsys):
    with pytest.raises(RuntimeError, match="計算結果が大きすぎます"):
        _run("say lerp(0, power(10.0, 308), 10);", capsys)
    with pytest.raises(RuntimeError, match="数値が大きすぎます"):
        _run("say lerp(0, power(10, 1000), 0.5);", capsys)


# 📌 最大公約数と最小公倍数
def test_gcd_and_lcm(capsys):
    out = _run(
        "say gcd(12, 18); say gcd(-12, 18);"
        "say gcd(0, 5); say gcd(0, 0);"
        "say lcm(4, 6); say lcm(-4, 6);"
        "say lcm(0, 5); say lcm(5, 0);",
        capsys,
    )

    assert out == (
        "AURORA: 6\nAURORA: 6\n"
        "AURORA: 5\nAURORA: 0\n"
        "AURORA: 12\nAURORA: 12\n"
        "AURORA: 0\nAURORA: 0\n"
    )


def test_gcd_and_lcm_accept_integer_valued_decimals(capsys):
    out = _run("say gcd(12.0, 18.0); say lcm(4.0, 6.0);", capsys)

    assert out == "AURORA: 6\nAURORA: 12\n"


@pytest.mark.parametrize(
    "source",
    [
        "say gcd(1.5, 3);",
        "say lcm(4, 2.5);",
    ],
)
def test_gcd_and_lcm_reject_non_integer(source, capsys):
    with pytest.raises(RuntimeError, match="は整数で書いてください"):
        _run(source, capsys)


# 📌 偶奇
def test_is_even_and_is_odd(capsys):
    out = _run(
        "say is_even(4); say is_even(-4); say is_even(0);"
        "say is_odd(5); say is_odd(-5); say is_odd(4.0);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say is_even(2.5);",
        "say is_odd(2.5);",
    ],
)
def test_even_and_odd_reject_non_integer(source, capsys):
    with pytest.raises(RuntimeError, match="は整数で書いてください"):
        _run(source, capsys)


# 📌 桁数を指定した丸め
def test_round_to_decimal_places(capsys):
    out = _run(
        "say round_to(1.234, 2); say round_to(1.005, 2);"
        "say round_to(-1.005, 2); say round_to(2.5, 0);"
        "say round_to(3, 2);",
        capsys,
    )

    assert out == (
        "AURORA: 1.23\nAURORA: 1.01\n"
        "AURORA: -1.01\nAURORA: 3.0\n"
        "AURORA: 3\n"
    )


def test_round_to_tens_and_hundreds(capsys):
    out = _run(
        "say round_to(1234, -2); say round_to(1250, -2);"
        "say round_to(-1250, -2); say round_to(1234.5, -1);",
        capsys,
    )

    assert out == (
        "AURORA: 1200\nAURORA: 1300\n"
        "AURORA: -1300\nAURORA: 1230\n"
    )


def test_round_to_digit_range_is_checked(capsys):
    with pytest.raises(
        RuntimeError,
        match="round_to の桁数は -100 から 100 までで書いてください",
    ):
        _run("say round_to(1.5, 101);", capsys)
    with pytest.raises(
        RuntimeError,
        match="round_to の桁数は -100 から 100 までで書いてください",
    ):
        _run("say round_to(150, -101);", capsys)
    with pytest.raises(
        RuntimeError, match="round_to の桁数は整数で書いてください"
    ):
        _run("say round_to(1.5, 1.5);", capsys)


# 📌 引数の型と個数
@pytest.mark.parametrize(
    "source",
    [
        'say divide_trunc("7", 2);',
        "say sign(true);",
        "say clamp(5, 0, [10]);",
        'say between(5, "0", 10);',
        "say lerp(0, 10, true);",
        'say gcd("12", 18);',
        "say is_even([4]);",
        'say round_to("1.5", 1);',
    ],
)
def test_number_expansion_rejects_non_number(source, capsys):
    with pytest.raises(RuntimeError, match="数値"):
        _run(source, capsys)


def test_number_expansion_arity_is_checked(capsys):
    with pytest.raises(
        RuntimeError, match="clamp の引数は 3 個ですが、2 個渡されています"
    ):
        _run("say clamp(5, 0);", capsys)
    with pytest.raises(
        RuntimeError,
        match="map_range の引数は 5 個ですが、4 個渡されています",
    ):
        _run("say map_range(15, 10, 20, 0);", capsys)


def test_user_recipe_shadows_number_expansion_builtin(capsys):
    out = _run(
        "recipe clamp(value, lower, upper) { serve value * 100; }"
        "say clamp(2, 0, 10);"
        "recipe is_even(value) { serve value == 2; }"
        "say is_even(4);",
        capsys,
    )

    assert out == "AURORA: 200\nAURORA: false\n"


def test_number_expansion_error_can_be_rescued(capsys):
    out = _run(
        "try { say divide_trunc(7, 0); }"
        "rescue problem { say problem; }",
        capsys,
    )

    assert out == "AURORA: line 1: 0 で割ることはできません\n"


# 📌 対話モード
def test_repl_number_expansion_builtins(capsys):
    out = _run_repl(
        ":help\nclamp(12, 0, 10)\nlerp(0, 10, 0.5)\n:quit\n",
        capsys,
    )

    assert "divide_trunc(a, b)" in out
    assert "\n10\n" in out
    assert out.rstrip().endswith("5.0")


# 📌 E2E
def test_cli_runs_number_expansion_program(tmp_path):
    program = tmp_path / "scaling.asl"
    program.write_text(
        "say divide_trunc(-7, 2);\n"
        "say clamp(12, 0, 10);\n"
        "say map_range(15, 10, 20, 0, 100);\n",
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
    assert result.stdout == "AURORA: -3\nAURORA: 10\nAURORA: 50.0\n"
    assert result.stderr == ""
