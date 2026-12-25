"""Phase 162 整数と割合の拡充 12 のテスト（#162）。

is_heptadecagonal_number / is_octadecagonal_number /
is_composite_number（判定）、heptadecagonal_number /
octadecagonal_number / octagonal_pyramidal_number /
narayana_number / recaman_number（数列）、
ratio_to_parts_per_quadrillion /
parts_per_quadrillion_to_ratio /
percent_to_parts_per_quadrillion /
parts_per_quadrillion_to_percent /
fraction_to_parts_per_quadrillion（割合）を確認する。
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


# 📌 十七角数・十八角数・合成数の判定
def test_figurate_and_composite_predicates(capsys):
    out = _run(
        "say is_heptadecagonal_number(0);"
        "say is_heptadecagonal_number(1);"
        "say is_heptadecagonal_number(17);"
        "say is_heptadecagonal_number(48);"
        "say is_heptadecagonal_number(94);"
        "say is_heptadecagonal_number(49);"
        "say is_heptadecagonal_number(-48);"
        "say is_octadecagonal_number(0);"
        "say is_octadecagonal_number(1);"
        "say is_octadecagonal_number(18);"
        "say is_octadecagonal_number(51);"
        "say is_octadecagonal_number(100);"
        "say is_octadecagonal_number(52);"
        "say is_octadecagonal_number(-51);"
        "say is_composite_number(4);"
        "say is_composite_number(9);"
        "say is_composite_number(91);"
        "say is_composite_number(2);"
        "say is_composite_number(7);"
        "say is_composite_number(1);"
        "say is_composite_number(0);"
        "say is_composite_number(-9);",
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
        "AURORA: false\nAURORA: false\nAURORA: false\n"
        "AURORA: false\nAURORA: false\n"
    )
    # 💡 整数値の小数も受け付け、形の違う入力は知らせる。
    assert _run("say is_composite_number(9.0);", capsys) == (
        "AURORA: true\n"
    )
    assert "整数で書いてください" in _error(
        "say is_heptadecagonal_number(1.5);"
    )
    assert "数値で書いてください" in _error(
        'say is_octadecagonal_number("51");'
    )


# 📌 数列の値と範囲
def test_sequences(capsys):
    out = _run(
        "say heptadecagonal_number(0);"
        "say heptadecagonal_number(1);"
        "say heptadecagonal_number(4);"
        "say heptadecagonal_number(10);"
        "say octadecagonal_number(0);"
        "say octadecagonal_number(1);"
        "say octadecagonal_number(4);"
        "say octadecagonal_number(10);"
        "say octagonal_pyramidal_number(0);"
        "say octagonal_pyramidal_number(1);"
        "say octagonal_pyramidal_number(4);"
        "say octagonal_pyramidal_number(10);"
        "say narayana_number(0); say narayana_number(1);"
        "say narayana_number(2); say narayana_number(10);"
        "say recaman_number(0); say recaman_number(1);"
        "say recaman_number(5); say recaman_number(10);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 94\nAURORA: 685\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 100\nAURORA: 730\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 70\nAURORA: 1045\n"
        "AURORA: 1\nAURORA: 1\nAURORA: 1\nAURORA: 28\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 7\nAURORA: 11\n"
    )
    # 💡 判定と計算が往復する。
    assert _run(
        "say is_heptadecagonal_number(heptadecagonal_number(100));"
        "say is_octadecagonal_number(octadecagonal_number(100));",
        capsys,
    ) == "AURORA: true\nAURORA: true\n"
    for source in (
        "say heptadecagonal_number(1000001);",
        "say octadecagonal_number(-1);",
        "say octagonal_pyramidal_number(1000001);",
        "say narayana_number(10001);",
        "say recaman_number(-1);",
    ):
        assert "までで書いてください" in _error(source)


# 📌 比・割合・分数と ppq の変換
def test_parts_per_quadrillion_and_fractions(capsys):
    out = _run(
        "say ratio_to_parts_per_quadrillion(0.000000000000125);"
        "say ratio_to_parts_per_quadrillion(0);"
        "say ratio_to_parts_per_quadrillion(-0.00000000000005);"
        "say parts_per_quadrillion_to_ratio(125);"
        "say parts_per_quadrillion_to_ratio(0);"
        "say parts_per_quadrillion_to_ratio(-50);"
        "say percent_to_parts_per_quadrillion(0.0000000000125);"
        "say percent_to_parts_per_quadrillion(100);"
        "say parts_per_quadrillion_to_percent(125);"
        "say parts_per_quadrillion_to_percent(1000000000000000);"
        "say fraction_to_parts_per_quadrillion(1, 8000000000000);"
        "say fraction_to_parts_per_quadrillion(-1, 4);"
        "say fraction_to_parts_per_quadrillion(3, 2);",
        capsys,
    )

    assert out == (
        "AURORA: 125.0\nAURORA: 0.0\nAURORA: -50.0\n"
        "AURORA: 1.25e-13\nAURORA: 0.0\nAURORA: -5e-14\n"
        "AURORA: 125.0\nAURORA: 1000000000000000.0\n"
        "AURORA: 1.25e-11\nAURORA: 100.0\n"
        "AURORA: 125.0\n"
        "AURORA: -250000000000000.0\n"
        "AURORA: 1500000000000000.0\n"
    )
    assert "数値だけです" in _error(
        'say ratio_to_parts_per_quadrillion("0.000000000000125");'
    )
    assert "数値だけです" in _error(
        'say percent_to_parts_per_quadrillion("0.0000000000125");'
    )
    assert "分母に 0 は渡せません" in _error(
        "say fraction_to_parts_per_quadrillion(1, 0);"
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe recaman_number(value) { serve value + 1; }"
        "say recaman_number(4);",
        capsys,
    )

    assert out == "AURORA: 5\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say recaman_number(10001); } rescue problem {"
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
    assert "is_heptadecagonal_number" in out
    assert "fraction_to_parts_per_quadrillion" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/hopping.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 70" in result.stdout
