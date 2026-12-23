"""Phase 9 数値まわりの組み込みのテスト（#9）。

丸め（floor / ceil / trunc / round）・絶対値・最大最小・平方根・
累乗・乱数（random / seed）と余り演算子 % を、字句解析から
評価まで通して確認する。乱数は種を固定して並びを固定する。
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


# 📌 丸め
def test_floor_ceil_trunc(capsys):
    out = _run(
        "say floor(2.9); say floor(-2.1);"
        "say ceil(2.1); say ceil(-2.9);"
        "say trunc(2.9); say trunc(-2.9);",
        capsys,
    )

    assert out == (
        "AURORA: 2\nAURORA: -3\n"
        "AURORA: 3\nAURORA: -2\n"
        "AURORA: 2\nAURORA: -2\n"
    )


def test_round_is_half_away_from_zero(capsys):
    out = _run(
        "say round(2.5); say round(-2.5);"
        "say round(2.4); say round(-2.4); say round(0.5);",
        capsys,
    )

    assert out == (
        "AURORA: 3\nAURORA: -3\n"
        "AURORA: 2\nAURORA: -2\nAURORA: 1\n"
    )


def test_rounding_of_integer_is_itself(capsys):
    out = _run(
        "say floor(3); say ceil(-3); say trunc(3.0); say round(-3);",
        capsys,
    )

    assert out == "AURORA: 3\nAURORA: -3\nAURORA: 3\nAURORA: -3\n"


# 📌 絶対値・最大最小
def test_abs_min_max(capsys):
    out = _run(
        "say abs(-3); say abs(2.5); say abs(0);"
        "say min(3, 7); say max(3, 7);"
        "say min(3.5, 3); say max(-1, -5);",
        capsys,
    )

    assert out == (
        "AURORA: 3\nAURORA: 2.5\nAURORA: 0\n"
        "AURORA: 3\nAURORA: 7\n"
        "AURORA: 3\nAURORA: -1\n"
    )


def test_min_max_can_be_nested(capsys):
    out = _run("say max(min(10, 4), 2);", capsys)

    assert out == "AURORA: 4\n"


# 📌 平方根・累乗
def test_sqrt_and_power(capsys):
    out = _run(
        "say sqrt(16); say sqrt(0);"
        "say power(2, 10); say power(9, 0.5);"
        "say power(2, -2); say power(5, 0); say power(-2, 3);",
        capsys,
    )

    assert out == (
        "AURORA: 4.0\nAURORA: 0.0\n"
        "AURORA: 1024\nAURORA: 3.0\n"
        "AURORA: 0.25\nAURORA: 1\nAURORA: -8\n"
    )


def test_sqrt_of_negative_is_error(capsys):
    with pytest.raises(RuntimeError, match="sqrt に負の数は渡せません"):
        _run("say sqrt(-1);", capsys)


def test_power_errors(capsys):
    with pytest.raises(
        RuntimeError, match="0 を負の数で累乗することはできません"
    ):
        _run("say power(0, -1);", capsys)
    with pytest.raises(
        RuntimeError, match="負の数を小数で累乗することはできません"
    ):
        _run("say power(-2, 0.5);", capsys)
    with pytest.raises(RuntimeError, match="計算結果が大きすぎます"):
        _run("say power(10, 100000);", capsys)
    with pytest.raises(RuntimeError, match="計算結果が大きすぎます"):
        _run("say power(10.0, 10000);", capsys)


# 📌 乱数
def test_random_with_seed_is_reproducible(capsys):
    out = _run(
        "seed(42);"
        "say random(1, 6); say random(1, 6);"
        "say random(1, 6); say random(0, 100);",
        capsys,
    )

    assert out == "AURORA: 2\nAURORA: 2\nAURORA: 1\nAURORA: 5\n"


def test_reseeding_restarts_the_sequence(capsys):
    out = _run(
        "seed(42); say random(1, 6); say random(1, 6);"
        "seed(42); say random(1, 6);",
        capsys,
    )

    assert out == "AURORA: 2\nAURORA: 2\nAURORA: 2\n"


def test_seed_returns_the_seed(capsys):
    out = _run("say seed(7); add kept = seed(-3); say kept;", capsys)

    assert out == "AURORA: 7\nAURORA: -3\n"


def test_random_stays_in_range(capsys):
    out = _run(
        "seed(1); add smallest = 100; add largest = 0; add roll = 0;"
        "repeat 200 {"
        "  roll = random(3, 9);"
        "  smallest = min(smallest, roll);"
        "  largest = max(largest, roll);"
        "}"
        "say smallest >= 3; say largest <= 9;",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: true\n"


def test_random_with_single_candidate(capsys):
    out = _run("seed(42); say random(5, 5); say random(1, 6);", capsys)

    # 🎲 候補が 1 つでも生成器は進むので、次は並びの 2 つ目になる。
    assert out == "AURORA: 5\nAURORA: 2\n"


def test_random_errors(capsys):
    with pytest.raises(
        RuntimeError, match="random の下限は上限以下で書いてください"
    ):
        _run("say random(6, 1);", capsys)
    with pytest.raises(
        RuntimeError, match="random の下限は整数で書いてください"
    ):
        _run("say random(1.5, 6);", capsys)
    with pytest.raises(
        RuntimeError, match="random の上限は数値で書いてください"
    ):
        _run('say random(1, "6");', capsys)
    with pytest.raises(RuntimeError, match="random の範囲が大きすぎます"):
        _run("say random(0, power(2, 64));", capsys)
    with pytest.raises(
        RuntimeError, match="seed の種は整数で書いてください"
    ):
        _run("seed(1.5);", capsys)


def test_evaluator_seed_fixes_the_sequence(capsys):
    Evaluator(seed=42).evaluate(
        _parse("say random(1, 6); say random(1, 6);")
    )

    assert capsys.readouterr().out == "AURORA: 2\nAURORA: 2\n"


# 📌 余り
def test_remainder_operator(capsys):
    out = _run(
        "say 10 % 3; say -10 % 3; say 10 % -3; say 5.5 % 2;",
        capsys,
    )

    assert out == "AURORA: 1\nAURORA: 2\nAURORA: -2\nAURORA: 1.5\n"


def test_remainder_has_multiplicative_precedence(capsys):
    out = _run("say 2 + 10 % 3 * 2; say 20 % 6 % 4;", capsys)

    assert out == "AURORA: 4\nAURORA: 2\n"


def test_remainder_by_zero_is_error(capsys):
    with pytest.raises(
        RuntimeError, match="0 で割った余りは求められません"
    ):
        _run("say 10 % 0;", capsys)


def test_remainder_of_non_number_is_error(capsys):
    with pytest.raises(RuntimeError, match="計算できるのは数値だけです"):
        _run('say "10" % 3;', capsys)


# 📌 引数の型と個数
@pytest.mark.parametrize(
    "source",
    [
        'say floor("2.9");',
        "say abs(true);",
        "say min(1, [2]);",
        'say sqrt("16");',
    ],
)
def test_numeric_builtin_rejects_non_number(source, capsys):
    with pytest.raises(RuntimeError, match="に渡せるのは数値だけです"):
        _run(source, capsys)


def test_numeric_builtin_arity_is_checked(capsys):
    with pytest.raises(
        RuntimeError, match="floor の引数は 1 個ですが、2 個渡されています"
    ):
        _run("say floor(1, 2);", capsys)
    with pytest.raises(
        RuntimeError, match="random の引数は 2 個ですが、1 個渡されています"
    ):
        _run("say random(6);", capsys)


def test_user_recipe_shadows_builtin(capsys):
    out = _run(
        "recipe floor(value) { serve value * 100; } say floor(2);",
        capsys,
    )

    assert out == "AURORA: 200\n"


def test_numeric_builtin_error_can_be_rescued(capsys):
    out = _run(
        "try { say sqrt(-1); } rescue problem { say problem; }",
        capsys,
    )

    assert out == "AURORA: line 1: sqrt に負の数は渡せません\n"


# 📌 対話モード
def test_repl_numeric_builtins_and_remainder(capsys):
    out = _run_repl("seed(42)\nrandom(1, 6)\n10 %\n3\n:quit\n", capsys)

    assert "2\n" in out
    assert out.rstrip().endswith("1")


# 📌 E2E
def test_cli_runs_numeric_program(tmp_path):
    program = tmp_path / "measuring.asl"
    program.write_text(
        "seed(42);\nsay random(1, 6);\nsay 17 % 6;\n", encoding="utf-8"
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
    assert result.stdout == "AURORA: 2\nAURORA: 5\n"
    assert result.stderr == ""
