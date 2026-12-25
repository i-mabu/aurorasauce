"""Phase 166 整数と割合の拡充 13 のテスト（#170）。

is_nonadecagonal_number / is_icosagonal_number /
is_powerful_number（判定）、nonadecagonal_number /
icosagonal_number / nonagonal_pyramidal_number /
hofstadter_q_number / integer_partition_number（数列）、
ratio_to_parts_per_quintillion /
parts_per_quintillion_to_ratio /
percent_to_parts_per_quintillion /
parts_per_quintillion_to_percent /
fraction_to_parts_per_quintillion（割合）を確認する。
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


# 📌 十九角数・二十角数・冪力数の判定
def test_figurate_and_powerful_predicates(capsys):
    out = _run(
        "say is_nonadecagonal_number(0);"
        "say is_nonadecagonal_number(1);"
        "say is_nonadecagonal_number(19);"
        "say is_nonadecagonal_number(54);"
        "say is_nonadecagonal_number(106);"
        "say is_nonadecagonal_number(55);"
        "say is_nonadecagonal_number(-54);"
        "say is_icosagonal_number(0);"
        "say is_icosagonal_number(1);"
        "say is_icosagonal_number(20);"
        "say is_icosagonal_number(57);"
        "say is_icosagonal_number(112);"
        "say is_icosagonal_number(58);"
        "say is_icosagonal_number(-57);"
        "say is_powerful_number(1);"
        "say is_powerful_number(4);"
        "say is_powerful_number(8);"
        "say is_powerful_number(9);"
        "say is_powerful_number(36);"
        "say is_powerful_number(72);"
        "say is_powerful_number(2);"
        "say is_powerful_number(6);"
        "say is_powerful_number(12);"
        "say is_powerful_number(0);"
        "say is_powerful_number(-36);",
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
    assert _run("say is_powerful_number(36.0);", capsys) == (
        "AURORA: true\n"
    )
    assert "整数で書いてください" in _error(
        "say is_nonadecagonal_number(1.5);"
    )
    assert "数値で書いてください" in _error(
        'say is_icosagonal_number("57");'
    )
    assert "1000000000000 以下" in _error(
        "say is_powerful_number(1000000000001);"
    )


# 📌 数列の値と範囲
def test_sequences(capsys):
    out = _run(
        "say nonadecagonal_number(0);"
        "say nonadecagonal_number(1);"
        "say nonadecagonal_number(4);"
        "say nonadecagonal_number(10);"
        "say icosagonal_number(0);"
        "say icosagonal_number(1);"
        "say icosagonal_number(4);"
        "say icosagonal_number(10);"
        "say nonagonal_pyramidal_number(0);"
        "say nonagonal_pyramidal_number(1);"
        "say nonagonal_pyramidal_number(4);"
        "say nonagonal_pyramidal_number(10);"
        "say hofstadter_q_number(0);"
        "say hofstadter_q_number(1);"
        "say hofstadter_q_number(2);"
        "say hofstadter_q_number(10);"
        "say integer_partition_number(0);"
        "say integer_partition_number(1);"
        "say integer_partition_number(5);"
        "say integer_partition_number(10);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 106\nAURORA: 775\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 112\nAURORA: 820\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 80\nAURORA: 1210\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 1\nAURORA: 6\n"
        "AURORA: 1\nAURORA: 1\nAURORA: 7\nAURORA: 42\n"
    )
    # 💡 判定と計算が往復する。
    assert _run(
        "say is_nonadecagonal_number(nonadecagonal_number(100));"
        "say is_icosagonal_number(icosagonal_number(100));",
        capsys,
    ) == "AURORA: true\nAURORA: true\n"
    for source in (
        "say nonadecagonal_number(1000001);",
        "say icosagonal_number(-1);",
        "say nonagonal_pyramidal_number(1000001);",
        "say hofstadter_q_number(10001);",
        "say integer_partition_number(-1);",
    ):
        assert "までで書いてください" in _error(source)


# 📌 比・割合・分数と parts per quintillion の変換
def test_parts_per_quintillion_and_fractions(capsys):
    out = _run(
        "say ratio_to_parts_per_quintillion(0.00000000000000125);"
        "say ratio_to_parts_per_quintillion(0);"
        "say ratio_to_parts_per_quintillion(-0.00000000000000125);"
        "say parts_per_quintillion_to_ratio(1250);"
        "say parts_per_quintillion_to_ratio(0);"
        "say parts_per_quintillion_to_ratio(-500);"
        "say percent_to_parts_per_quintillion(0.000000000000125);"
        "say percent_to_parts_per_quintillion(100);"
        "say parts_per_quintillion_to_percent(1250);"
        "say parts_per_quintillion_to_percent(1000000000000000000);"
        "say fraction_to_parts_per_quintillion(1, 800000000000000);"
        "say fraction_to_parts_per_quintillion(-1, 4);"
        "say fraction_to_parts_per_quintillion(3, 2);",
        capsys,
    )

    assert out == (
        "AURORA: 1250.0\nAURORA: 0.0\nAURORA: -1250.0\n"
        "AURORA: 1.25e-15\nAURORA: 0.0\nAURORA: -5e-16\n"
        "AURORA: 1250.0\nAURORA: 1e+18\n"
        "AURORA: 1.25e-13\nAURORA: 100.0\n"
        "AURORA: 1250.0\n"
        "AURORA: -2.5e+17\n"
        "AURORA: 1.5e+18\n"
    )
    assert "数値だけです" in _error(
        'say ratio_to_parts_per_quintillion("0.00000000000000125");'
    )
    assert "数値だけです" in _error(
        'say percent_to_parts_per_quintillion("0.000000000000125");'
    )
    assert "分母に 0 は渡せません" in _error(
        "say fraction_to_parts_per_quintillion(1, 0);"
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe integer_partition_number(value) {"
        " serve value + 1; }"
        "say integer_partition_number(4);",
        capsys,
    )

    assert out == "AURORA: 5\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say integer_partition_number(10001); }"
        " rescue problem {"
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
    assert "is_nonadecagonal_number" in out
    assert "fraction_to_parts_per_quintillion" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/parting.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 80" in result.stdout
