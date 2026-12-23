"""Phase 79 整数と割合の拡充 4 のテスト（#79）。

is_abundant_number / is_deficient_number / aliquot_sum（約数の
合計まわり）、mobius_function / liouville_function（素因数の
個数）、integer_log2 / bit_count / bit_length /
trailing_zeros / one_bit_ratio（2 進数の桁）、
percent_point_change / percent_to_ratio / remaining_percent
（割合）を確認する。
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


# 📌 過剰数・不足数と、自分を除く約数の合計
def test_abundant_and_deficient(capsys):
    out = _run(
        "say is_abundant_number(12); say is_abundant_number(28);"
        "say is_abundant_number(8); say is_abundant_number(0);"
        "say is_abundant_number(-12);"
        "say is_deficient_number(8); say is_deficient_number(28);"
        "say is_deficient_number(12); say is_deficient_number(1);"
        "say is_deficient_number(0);",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: false\nAURORA: false\n"
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: true\nAURORA: false\n"
    )


def test_aliquot_sum(capsys):
    out = _run(
        "say aliquot_sum(12); say aliquot_sum(28);"
        "say aliquot_sum(1); say aliquot_sum(-12);"
        "say aliquot_sum(13);",
        capsys,
    )

    assert out == (
        "AURORA: 16\nAURORA: 28\nAURORA: 0\n"
        "AURORA: 16\nAURORA: 1\n"
    )


def test_divisor_sum_errors():
    assert "aliquot_sum の値は 0 でない" in _error(
        "say aliquot_sum(0);"
    )
    assert "1000000000000 以下" in _error(
        "say is_abundant_number(1000000000001);"
    )
    assert "1000000000000 以下" in _error(
        "say aliquot_sum(1000000000001);"
    )


# 📌 素因数の個数から決まる -1 / 0 / 1
def test_mobius_function(capsys):
    out = _run(
        "say mobius_function(1); say mobius_function(2);"
        "say mobius_function(6); say mobius_function(30);"
        "say mobius_function(4); say mobius_function(12);",
        capsys,
    )

    assert out == (
        "AURORA: 1\nAURORA: -1\nAURORA: 1\n"
        "AURORA: -1\nAURORA: 0\nAURORA: 0\n"
    )


def test_liouville_function(capsys):
    out = _run(
        "say liouville_function(1); say liouville_function(2);"
        "say liouville_function(4); say liouville_function(6);"
        "say liouville_function(12); say liouville_function(30);",
        capsys,
    )

    assert out == (
        "AURORA: 1\nAURORA: -1\nAURORA: 1\n"
        "AURORA: 1\nAURORA: -1\nAURORA: -1\n"
    )


def test_mobius_and_liouville_errors():
    assert "mobius_function の値は 1 から" in _error(
        "say mobius_function(0);"
    )
    assert "liouville_function の値は 1 から" in _error(
        "say liouville_function(-2);"
    )
    assert "整数で書いてください" in _error(
        "say mobius_function(1.5);"
    )


# 📌 2 の何乗まで収まるかと、2 進数の桁
def test_integer_log2(capsys):
    out = _run(
        "say integer_log2(1); say integer_log2(2);"
        "say integer_log2(3); say integer_log2(1000);"
        "say integer_log2(1024);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 1\n"
        "AURORA: 9\nAURORA: 10\n"
    )


def test_bit_builtins(capsys):
    out = _run(
        "say bit_count(13); say bit_count(0); say bit_count(-13);"
        "say bit_length(13); say bit_length(0);"
        "say bit_length(-8);"
        "say trailing_zeros(40); say trailing_zeros(7);"
        "say trailing_zeros(-24);"
        "say one_bit_ratio(13); say one_bit_ratio(0);"
        "say one_bit_ratio(8); say one_bit_ratio(7);",
        capsys,
    )

    assert out == (
        "AURORA: 3\nAURORA: 0\nAURORA: 3\n"
        "AURORA: 4\nAURORA: 0\nAURORA: 4\n"
        "AURORA: 3\nAURORA: 0\nAURORA: 3\n"
        "AURORA: 0.75\nAURORA: 0.0\n"
        "AURORA: 0.25\nAURORA: 1.0\n"
    )


def test_bit_errors():
    assert "integer_log2 の値は 1 以上" in _error(
        "say integer_log2(0);"
    )
    assert "trailing_zeros に 0 は渡せません" in _error(
        "say trailing_zeros(0);"
    )
    assert "数値で書いてください" in _error('say bit_count("a");')


# 📌 割合のポイントの差・比への変換・残りの割合
def test_percent_point_change(capsys):
    out = _run(
        "say percent_point_change(20, 25);"
        "say percent_point_change(25, 20);"
        "say percent_point_change(20, 20);",
        capsys,
    )

    assert out == "AURORA: 5.0\nAURORA: -5.0\nAURORA: 0.0\n"


def test_percent_to_ratio(capsys):
    out = _run(
        "say percent_to_ratio(12.5); say percent_to_ratio(100);"
        "say percent_to_ratio(0); say percent_to_ratio(-25);",
        capsys,
    )

    assert out == (
        "AURORA: 0.125\nAURORA: 1.0\n"
        "AURORA: 0.0\nAURORA: -0.25\n"
    )


def test_remaining_percent(capsys):
    out = _run(
        "say remaining_percent(30, 200);"
        "say remaining_percent(0, 200);"
        "say remaining_percent(200, 200);"
        "say remaining_percent(250, 200);",
        capsys,
    )

    assert out == (
        "AURORA: 85.0\nAURORA: 100.0\n"
        "AURORA: 0.0\nAURORA: -25.0\n"
    )


def test_percent_errors():
    assert "remaining_percent の全体に 0 は渡せません" in _error(
        "say remaining_percent(1, 0);"
    )
    assert "渡せるのは数値だけです" in _error(
        'say percent_point_change("a", 1);'
    )
    assert "渡せるのは数値だけです" in _error(
        'say percent_to_ratio("a");'
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe bit_count(value) { serve value + 1; }"
        "say bit_count(13);",
        capsys,
    )

    assert out == "AURORA: 14\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say trailing_zeros(0); } rescue problem {"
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
    assert "is_abundant_number" in out
    assert "remaining_percent" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/apportioning.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 85.0" in result.stdout
