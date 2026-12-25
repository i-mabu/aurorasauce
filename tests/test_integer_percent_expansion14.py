"""Phase 170 整数と割合の拡充 14 のテスト（#176）。

is_henicosagonal_number / is_docosagonal_number /
is_kaprekar_number（判定）、henicosagonal_number /
docosagonal_number / decagonal_pyramidal_number /
derangement_number / euler_up_down_number（数列）、
ratio_to_parts_per_sextillion /
parts_per_sextillion_to_ratio /
percent_to_parts_per_sextillion /
parts_per_sextillion_to_percent /
fraction_to_parts_per_sextillion（割合）を確認する。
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


# 📌 二十一角数・二十二角数・カプレカ数の判定
def test_figurate_and_kaprekar_predicates(capsys):
    out = _run(
        "say is_henicosagonal_number(0);"
        "say is_henicosagonal_number(1);"
        "say is_henicosagonal_number(21);"
        "say is_henicosagonal_number(60);"
        "say is_henicosagonal_number(118);"
        "say is_henicosagonal_number(61);"
        "say is_henicosagonal_number(-60);"
        "say is_docosagonal_number(0);"
        "say is_docosagonal_number(1);"
        "say is_docosagonal_number(22);"
        "say is_docosagonal_number(63);"
        "say is_docosagonal_number(124);"
        "say is_docosagonal_number(64);"
        "say is_docosagonal_number(-63);"
        "say is_kaprekar_number(1);"
        "say is_kaprekar_number(9);"
        "say is_kaprekar_number(45);"
        "say is_kaprekar_number(55);"
        "say is_kaprekar_number(99);"
        "say is_kaprekar_number(297);"
        "say is_kaprekar_number(4879);"
        "say is_kaprekar_number(10);"
        "say is_kaprekar_number(46);"
        "say is_kaprekar_number(0);"
        "say is_kaprekar_number(-45);",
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
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: false\nAURORA: false\n"
    )
    # 💡 整数値の小数も受け付け、形の違う入力は知らせる。
    assert _run("say is_kaprekar_number(45.0);", capsys) == (
        "AURORA: true\n"
    )
    assert "整数で書いてください" in _error(
        "say is_henicosagonal_number(1.5);"
    )
    assert "数値で書いてください" in _error(
        'say is_docosagonal_number("63");'
    )


# 📌 数列の値と範囲
def test_sequences(capsys):
    out = _run(
        "say henicosagonal_number(0);"
        "say henicosagonal_number(1);"
        "say henicosagonal_number(4);"
        "say henicosagonal_number(10);"
        "say docosagonal_number(0);"
        "say docosagonal_number(1);"
        "say docosagonal_number(4);"
        "say docosagonal_number(10);"
        "say decagonal_pyramidal_number(0);"
        "say decagonal_pyramidal_number(1);"
        "say decagonal_pyramidal_number(4);"
        "say decagonal_pyramidal_number(10);"
        "say derangement_number(0);"
        "say derangement_number(1);"
        "say derangement_number(5);"
        "say derangement_number(10);"
        "say euler_up_down_number(0);"
        "say euler_up_down_number(1);"
        "say euler_up_down_number(6);"
        "say euler_up_down_number(10);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 118\nAURORA: 865\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 124\nAURORA: 910\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 90\nAURORA: 1375\n"
        "AURORA: 1\nAURORA: 0\nAURORA: 44\nAURORA: 1334961\n"
        "AURORA: 1\nAURORA: 1\nAURORA: 61\nAURORA: 50521\n"
    )
    # 💡 判定と計算が往復する。
    assert _run(
        "say is_henicosagonal_number(henicosagonal_number(100));"
        "say is_docosagonal_number(docosagonal_number(100));",
        capsys,
    ) == "AURORA: true\nAURORA: true\n"
    for source in (
        "say henicosagonal_number(1000001);",
        "say docosagonal_number(-1);",
        "say decagonal_pyramidal_number(1000001);",
        "say derangement_number(10001);",
        "say euler_up_down_number(1001);",
    ):
        assert "までで書いてください" in _error(source)


# 📌 比・割合・分数と parts per sextillion の変換
def test_parts_per_sextillion_and_fractions(capsys):
    out = _run(
        "say ratio_to_parts_per_sextillion(0.00000000000000000125);"
        "say ratio_to_parts_per_sextillion(0);"
        "say ratio_to_parts_per_sextillion(-0.00000000000000000125);"
        "say parts_per_sextillion_to_ratio(1250);"
        "say parts_per_sextillion_to_ratio(0);"
        "say parts_per_sextillion_to_ratio(-500);"
        "say percent_to_parts_per_sextillion(0.000000000000000125);"
        "say percent_to_parts_per_sextillion(100);"
        "say parts_per_sextillion_to_percent(1250);"
        "say parts_per_sextillion_to_percent(1000000000000000000000);"
        "say fraction_to_parts_per_sextillion(1, 800000000000000000);"
        "say fraction_to_parts_per_sextillion(-1, 4);"
        "say fraction_to_parts_per_sextillion(3, 2);",
        capsys,
    )

    assert out == (
        "AURORA: 1250.0\nAURORA: 0.0\nAURORA: -1250.0\n"
        "AURORA: 1.25e-18\nAURORA: 0.0\nAURORA: -5e-19\n"
        "AURORA: 1250.0\nAURORA: 1e+21\n"
        "AURORA: 1.25e-16\nAURORA: 100.0\n"
        "AURORA: 1250.0\n"
        "AURORA: -2.5e+20\n"
        "AURORA: 1.5e+21\n"
    )
    assert "数値だけです" in _error(
        'say ratio_to_parts_per_sextillion("0.00000000000000000125");'
    )
    assert "数値だけです" in _error(
        'say percent_to_parts_per_sextillion("0.000000000000000125");'
    )
    assert "分母に 0 は渡せません" in _error(
        "say fraction_to_parts_per_sextillion(1, 0);"
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe derangement_number(value) {"
        " serve value + 1; }"
        "say derangement_number(4);",
        capsys,
    )

    assert out == "AURORA: 5\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say euler_up_down_number(1001); }"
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
    assert "is_henicosagonal_number" in out
    assert "fraction_to_parts_per_sextillion" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/permuting.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 90" in result.stdout
