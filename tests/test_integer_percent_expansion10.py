"""Phase 145 整数と割合の拡充 10 のテスト（#145）。

is_tridecagonal_number / is_tetradecagonal_number /
is_smith_number（判定）、tridecagonal_number /
tetradecagonal_number / hexagonal_pyramidal_number /
tribonacci_number / padovan_number（数列）、
ratio_to_parts_per_billion / parts_per_billion_to_ratio /
percent_to_parts_per_billion / parts_per_billion_to_percent /
fraction_to_parts_per_billion（割合）を確認する。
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


# 📌 十三角数・十四角数・スミス数の判定
def test_figurate_and_smith_predicates(capsys):
    out = _run(
        "say is_tridecagonal_number(0);"
        "say is_tridecagonal_number(1);"
        "say is_tridecagonal_number(13);"
        "say is_tridecagonal_number(36);"
        "say is_tridecagonal_number(70);"
        "say is_tridecagonal_number(37);"
        "say is_tridecagonal_number(-36);"
        "say is_tetradecagonal_number(0);"
        "say is_tetradecagonal_number(1);"
        "say is_tetradecagonal_number(14);"
        "say is_tetradecagonal_number(39);"
        "say is_tetradecagonal_number(76);"
        "say is_tetradecagonal_number(40);"
        "say is_tetradecagonal_number(-39);"
        "say is_smith_number(4); say is_smith_number(22);"
        "say is_smith_number(27); say is_smith_number(58);"
        "say is_smith_number(85); say is_smith_number(94);"
        "say is_smith_number(6); say is_smith_number(7);"
        "say is_smith_number(1); say is_smith_number(0);"
        "say is_smith_number(-22);",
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
    assert _run("say is_smith_number(22.0);", capsys) == (
        "AURORA: true\n"
    )
    assert "整数で書いてください" in _error(
        "say is_tridecagonal_number(1.5);"
    )
    assert "数値で書いてください" in _error(
        'say is_tetradecagonal_number("39");'
    )
    assert "以下で書いてください" in _error(
        "say is_smith_number(1000000000001);"
    )


# 📌 数列の値と範囲
def test_sequences(capsys):
    out = _run(
        "say tridecagonal_number(0); say tridecagonal_number(1);"
        "say tridecagonal_number(4); say tridecagonal_number(10);"
        "say tetradecagonal_number(0);"
        "say tetradecagonal_number(1);"
        "say tetradecagonal_number(4);"
        "say tetradecagonal_number(10);"
        "say hexagonal_pyramidal_number(0);"
        "say hexagonal_pyramidal_number(1);"
        "say hexagonal_pyramidal_number(4);"
        "say hexagonal_pyramidal_number(10);"
        "say tribonacci_number(0); say tribonacci_number(2);"
        "say tribonacci_number(5); say tribonacci_number(10);"
        "say padovan_number(0); say padovan_number(2);"
        "say padovan_number(5); say padovan_number(10);",
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 1\nAURORA: 70\nAURORA: 505\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 76\nAURORA: 550\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 50\nAURORA: 715\n"
        "AURORA: 0\nAURORA: 1\nAURORA: 4\nAURORA: 81\n"
        "AURORA: 1\nAURORA: 1\nAURORA: 3\nAURORA: 12\n"
    )
    # 💡 判定と計算が往復する。
    assert _run(
        "say is_tridecagonal_number(tridecagonal_number(100));"
        "say is_tetradecagonal_number(tetradecagonal_number(100));",
        capsys,
    ) == "AURORA: true\nAURORA: true\n"
    for source in (
        "say tridecagonal_number(1000001);",
        "say tetradecagonal_number(-1);",
        "say hexagonal_pyramidal_number(1000001);",
        "say tribonacci_number(10001);",
        "say padovan_number(-1);",
    ):
        assert "までで書いてください" in _error(source)


# 📌 比・割合・分数と ppb の変換
def test_parts_per_billion_and_fractions(capsys):
    out = _run(
        "say ratio_to_parts_per_billion(0.000000125);"
        "say ratio_to_parts_per_billion(0);"
        "say ratio_to_parts_per_billion(-0.00000005);"
        "say parts_per_billion_to_ratio(125);"
        "say parts_per_billion_to_ratio(0);"
        "say parts_per_billion_to_ratio(-50);"
        "say percent_to_parts_per_billion(0.0000125);"
        "say percent_to_parts_per_billion(100);"
        "say parts_per_billion_to_percent(125);"
        "say parts_per_billion_to_percent(1000000000);"
        "say fraction_to_parts_per_billion(1, 8000000);"
        "say fraction_to_parts_per_billion(-1, 4);"
        "say fraction_to_parts_per_billion(3, 2);",
        capsys,
    )

    assert out == (
        "AURORA: 125.0\nAURORA: 0.0\nAURORA: -50.0\n"
        "AURORA: 1.25e-07\nAURORA: 0.0\nAURORA: -5e-08\n"
        "AURORA: 125.0\nAURORA: 1000000000.0\n"
        "AURORA: 1.25e-05\nAURORA: 100.0\n"
        "AURORA: 125.0\nAURORA: -250000000.0\n"
        "AURORA: 1500000000.0\n"
    )
    assert "数値だけです" in _error(
        'say ratio_to_parts_per_billion("0.000000125");'
    )
    assert "数値だけです" in _error(
        'say percent_to_parts_per_billion("0.0000125");'
    )
    assert "分母に 0 は渡せません" in _error(
        "say fraction_to_parts_per_billion(1, 0);"
    )


# 📌 同名レシピ優先・try / rescue・対話モード・サンプル
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe padovan_number(value) { serve value + 1; }"
        "say padovan_number(4);",
        capsys,
    )

    assert out == "AURORA: 5\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say padovan_number(10001); } rescue problem {"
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
    assert "is_tridecagonal_number" in out
    assert "fraction_to_parts_per_billion" in out


def test_example_runs():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/stacking.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 50" in result.stdout
