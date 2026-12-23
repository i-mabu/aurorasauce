"""Phase 23 数学の拡充（三角関数・対数など）のテスト（#23）。

定数・三角関数・逆三角関数・指数・対数を、ラジアン単位である
こと・定義域の外の日本語エラー・同名レシピ優先と合わせて確認する。
"""

import math
import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 定数
def test_constants(capsys):
    out = _run(
        'say format("{:.5f}", pi());'
        'say format("{:.5f}", e());'
        'say format("{:.5f}", tau());'
        "say tau() == 2 * pi();",
        capsys,
    )

    assert out == (
        "AURORA: 3.14159\n"
        "AURORA: 2.71828\n"
        "AURORA: 6.28319\n"
        "AURORA: true\n"
    )


# 📌 三角関数（角度はラジアン）
def test_trigonometric_functions_use_radians(capsys):
    out = _run(
        'say format("{:.3f}", sin(pi() / 2));'
        'say format("{:.3f}", cos(0));'
        'say format("{:.3f}", tan(pi() / 4));'
        'say format("{:.3f}", sin(radians(30)));'
        'say format("{:.1f}", degrees(pi()));'
        'say format("{:.5f}", radians(180));',
        capsys,
    )

    assert out == (
        "AURORA: 1.000\n"
        "AURORA: 1.000\n"
        "AURORA: 1.000\n"
        "AURORA: 0.500\n"
        "AURORA: 180.0\n"
        "AURORA: 3.14159\n"
    )


def test_inverse_trigonometric_and_hypot(capsys):
    out = _run(
        'say format("{:.1f}", degrees(asin(1)));'
        'say format("{:.1f}", degrees(acos(0)));'
        'say format("{:.1f}", degrees(atan(1)));'
        'say format("{:.1f}", degrees(atan2(1, 1)));'
        'say format("{:.1f}", degrees(atan2(1, -1)));'
        "say hypot(3, 4);"
        "say hypot(0, 0);",
        capsys,
    )

    assert out == (
        "AURORA: 90.0\n"
        "AURORA: 90.0\n"
        "AURORA: 45.0\n"
        "AURORA: 45.0\n"
        "AURORA: 135.0\n"
        "AURORA: 5.0\n"
        "AURORA: 0.0\n"
    )


# 📌 指数・対数
def test_exp_and_logarithms(capsys):
    out = _run(
        "say exp(0);"
        'say format("{:.5f}", exp(1));'
        "say log(e());"
        "say log(8, 2);"
        "say log10(1000);"
        "say log2(8);"
        'say format("{:.3f}", log(exp(2)));',
        capsys,
    )

    assert out == (
        "AURORA: 1.0\n"
        "AURORA: 2.71828\n"
        "AURORA: 1.0\n"
        "AURORA: 3.0\n"
        "AURORA: 3.0\n"
        "AURORA: 3.0\n"
        "AURORA: 2.000\n"
    )


def test_results_are_decimals(capsys):
    out = _run(
        "say is_decimal(sin(0) + 0.5);"
        "say is_number(pi());"
        "say type_of(log(10));",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: true\nAURORA: 数値\n"


# 📌 定義域の外は日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say asin(2);", "asin に渡せるのは -1 から 1 までです"),
        ("say asin(-1.5);", "asin に渡せるのは -1 から 1 までです"),
        ("say acos(2);", "acos に渡せるのは -1 から 1 までです"),
        ("say log(0);", "log に渡せるのは正の数だけです"),
        ("say log(-1);", "log に渡せるのは正の数だけです"),
        ("say log10(0);", "log10 に渡せるのは正の数だけです"),
        ("say log2(-8);", "log2 に渡せるのは正の数だけです"),
        ("say log(8, 1);", "log の底は 1 でない正の数で書いてください"),
        ("say log(8, 0);", "log の底は 1 でない正の数で書いてください"),
        ("say log(8, -2);", "log の底は 1 でない正の数で書いてください"),
        ("say exp(10000);", "計算結果が大きすぎます"),
        ("say sin(power(10, 400));", "数値が大きすぎます"),
        ("say hypot(power(10, 308) * 10, 1);", "数値が大きすぎます"),
        ("say degrees(power(10, 308) * 10);", "数値が大きすぎます"),
    ],
)
def test_domain_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(source, capsys)


def test_domain_error_can_be_rescued(capsys):
    out = _run(
        "try { say log(0); } rescue problem { say problem; }",
        capsys,
    )

    assert out == "AURORA: line 1: log に渡せるのは正の数だけです\n"


# 📌 引数の型・個数
@pytest.mark.parametrize(
    "source",
    [
        'say sin("0");',
        "say cos(true);",
        "say log([10]);",
        "say atan2(1);",
        "say hypot(3, 4, 5);",
        "say pi(1);",
        "say log(8, 2, 3);",
        "say exp();",
    ],
)
def test_argument_errors(source, capsys):
    with pytest.raises(RuntimeError, match="line 1:"):
        _run(source, capsys)


def test_same_named_recipe_takes_priority(capsys):
    # 📐 同名のレシピを定義した場合はそちらが優先され、
    # 定数名の変数とも衝突しない。
    out = _run(
        "recipe sin(x) { serve x * 10; }"
        "recipe pi() { serve 3; }"
        "add e = 5;"
        "say sin(2);"
        "say pi();"
        "say e;",
        capsys,
    )

    assert out == "AURORA: 20\nAURORA: 3\nAURORA: 5\n"


def test_math_in_repl_and_help(capsys):
    out = _run_repl(":help\nsin(pi() / 2)\n:quit\n", capsys)

    assert "sin(角度)" in out
    assert "1.0" in out


def test_geometry_example_runs_as_program(tmp_path):
    # 🧪 サンプルを実ファイルとして実行する E2E。
    program = tmp_path / "geometry.asl"
    program.write_text(
        (ROOT / "examples" / "geometry.asl").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )

    assert result.returncode == 0
    assert "円周率は約3.14" in result.stdout
    assert math.isclose(math.pi, 3.14, abs_tol=0.01)
