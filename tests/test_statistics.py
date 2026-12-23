"""Phase 32 統計の拡充のテスト（#32）。

median / mode / modes / variance / sample_variance /
standard_deviation / sample_standard_deviation / quartiles /
percentile / minimum / maximum を、字句解析から評価・CLI・
対話モードまで通して確認する。元のリストは変えない。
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


# 📌 中央値（median）
def test_median_odd_and_even(capsys):
    out = _run(
        "say median([3, 1, 2]);"
        " say median([4, 1, 3, 2]);"
        " say median([7]);"
        " say median([2, 2]);"
        " say median([-5, 5]);"
        " say median([1.5, 2.5]);",
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 2.5\n"
        "AURORA: 7\n"
        "AURORA: 2\n"
        "AURORA: 0.0\n"
        "AURORA: 2.0\n"
    )


def test_median_keeps_original_order(capsys):
    out = _run(
        "add scores = [9, 1, 5]; say median(scores); say scores;",
        capsys,
    )

    assert out == "AURORA: 5\nAURORA: [9, 1, 5]\n"


# 📌 最頻値（mode / modes）
def test_mode_and_modes(capsys):
    out = _run(
        "say mode([1, 2, 2, 3]);"
        " say modes([1, 2, 2, 3]);"
        " say mode([3, 3, 2, 2, 1]);"
        " say modes([3, 3, 2, 2, 1]);"
        " say mode([5]);"
        " say modes([5]);",
        capsys,
    )

    # 💡 同点のとき mode は一番小さい値、modes は全部を返す。
    assert out == (
        "AURORA: 2\n"
        "AURORA: [2]\n"
        "AURORA: 2\n"
        "AURORA: [2, 3]\n"
        "AURORA: 5\n"
        "AURORA: [5]\n"
    )


def test_mode_all_distinct_and_int_float_same(capsys):
    out = _run(
        "say mode([3, 1, 2]);"
        " say modes([3, 1, 2]);"
        " say mode([1, 1.0, 2]);"
        " say modes([2.5, 2.5, 1]);",
        capsys,
    )

    # 💡 すべて 1 回ずつなら mode は最小値、modes は全部。
    # 1 と 1.0 は同じ値として数える。
    assert out == (
        "AURORA: 1\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: 1\n"
        "AURORA: [2.5]\n"
    )


# 📌 分散と標準偏差（母集団と標本）
def test_variance_and_standard_deviation(capsys):
    out = _run(
        "add data = [2, 4, 4, 4, 5, 5, 7, 9];"
        " say average(data);"
        " say variance(data);"
        " say standard_deviation(data);"
        " say sample_variance(data);"
        " say sample_standard_deviation(data);",
        capsys,
    )

    assert out == (
        "AURORA: 5.0\n"
        "AURORA: 4.0\n"
        "AURORA: 2.0\n"
        "AURORA: 4.571428571428571\n"
        "AURORA: 2.138089935299395\n"
    )


def test_variance_single_and_constant(capsys):
    out = _run(
        "say variance([7]);"
        " say standard_deviation([7]);"
        " say variance([3, 3, 3]);"
        " say sample_variance([3, 3]);"
        " say variance([1, 3]);"
        " say sample_variance([1, 3]);",
        capsys,
    )

    assert out == (
        "AURORA: 0.0\n"
        "AURORA: 0.0\n"
        "AURORA: 0.0\n"
        "AURORA: 0.0\n"
        "AURORA: 1.0\n"
        "AURORA: 2.0\n"
    )


def test_sample_variance_needs_two_values():
    for name in ("sample_variance", "sample_standard_deviation"):
        message = _error(f"say {name}([7]);")
        assert f"{name} には 2 個以上の数値が必要です" in message
        assert message.startswith("line 1: ")


# 📌 四分位数と百分位数
def test_quartiles(capsys):
    out = _run(
        "say quartiles([1, 2, 3, 4]);"
        " say quartiles([1, 2, 3, 4, 5]);"
        " say quartiles([7]);"
        " say quartiles([10, 10, 10, 10]);",
        capsys,
    )

    assert out == (
        "AURORA: [1.75, 2.5, 3.25]\n"
        "AURORA: [2, 3, 4]\n"
        "AURORA: [7, 7, 7]\n"
        "AURORA: [10, 10, 10]\n"
    )


def test_quartiles_middle_matches_median(capsys):
    out = _run(
        "add data = [8, 6, 9, 6, 7, 10, 6, 8];"
        " say quartiles(data)[1] == median(data);"
        " say quartiles(data);"
        " say data;",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: [6, 7.5, 8.25]\n" \
        "AURORA: [8, 6, 9, 6, 7, 10, 6, 8]\n"


def test_percentile(capsys):
    out = _run(
        "say percentile([1, 2, 3, 4], 0);"
        " say percentile([1, 2, 3, 4], 100);"
        " say percentile([1, 2, 3, 4], 50);"
        " say percentile([1, 2, 3, 4], 90);"
        " say percentile([1, 2, 3, 4], 25.0);"
        " say percentile([7], 30);",
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: 4\n"
        "AURORA: 2.5\n"
        "AURORA: 3.7\n"
        "AURORA: 1.75\n"
        "AURORA: 7\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say percentile([1, 2], -1);",
        "say percentile([1, 2], 101);",
        "say percentile([1, 2], 100.5);",
    ],
)
def test_percentile_out_of_range(source):
    message = _error(source)

    assert "percentile の百分位は 0 から 100 の間" in message


@pytest.mark.parametrize(
    "source",
    [
        'say percentile([1, 2], "50");',
        "say percentile([1, 2], true);",
        "say percentile([1, 2], [50]);",
    ],
)
def test_percentile_percent_must_be_number(source):
    message = _error(source)

    assert "percentile の百分位は有限の数値" in message


# 📌 リストの最小と最大
def test_minimum_and_maximum(capsys):
    out = _run(
        "say minimum([3, 1, 2]);"
        " say maximum([3, 1, 2]);"
        " say minimum([-2.5, 0]);"
        " say maximum([7]);"
        " say minimum([2, 2]);",
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: 3\n"
        "AURORA: -2.5\n"
        "AURORA: 7\n"
        "AURORA: 2\n"
    )


# 📌 形の違う入力の日本語エラー
@pytest.mark.parametrize(
    "name",
    [
        "median",
        "mode",
        "modes",
        "variance",
        "sample_variance",
        "standard_deviation",
        "sample_standard_deviation",
        "quartiles",
        "minimum",
        "maximum",
    ],
)
def test_empty_list_is_an_error(name):
    message = _error(f"say {name}([]);")

    assert f"空のリストの{name}は求められません" in message
    assert message.startswith("line 1: ")


def test_percentile_empty_list_is_an_error():
    message = _error("say percentile([], 50);")

    assert "空のリストのpercentileは求められません" in message


@pytest.mark.parametrize(
    "source,expected",
    [
        ("say median(3);", "median に渡せるのはリストだけです"),
        ('say median("123");', "median に渡せるのはリストだけです"),
        (
            'say median([1, "2", 3]);',
            "median できるのは数値だけのリストです",
        ),
        (
            "say median([1, true]);",
            "median できるのは数値だけのリストです",
        ),
        (
            "say variance([[1], [2]]);",
            "variance できるのは数値だけのリストです",
        ),
        (
            "say mode([1, false, 1]);",
            "mode できるのは数値だけのリストです",
        ),
        (
            "say quartiles([1, {}]);",
            "quartiles できるのは数値だけのリストです",
        ),
    ],
)
def test_wrong_shape_is_a_japanese_error(source, expected):
    message = _error(source)

    assert expected in message
    assert message.startswith("line 1: ")


def test_non_finite_values_are_an_error(capsys):
    # 💡 無限大は小数の掛け算の結果などから生まれることがある。
    out = _run(
        "add big = power(10.0, 308) * 10;"
        " try { say median([1, big]); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "有限の数値だけのリストです" in out


def test_wrong_arity_is_an_error():
    assert "median の引数は 1 個ですが" in _error("say median();")
    assert "median の引数は 1 個ですが" in _error(
        "say median([1], [2]);"
    )
    assert "percentile の引数は 2 個ですが" in _error(
        "say percentile([1, 2]);"
    )


def test_error_line_number_and_rescue(capsys):
    out = _run(
        "add scores = [];\n"
        "try {\n"
        "  say median(scores);\n"
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == "AURORA: line 3: 空のリストのmedianは求められません\n"


def test_too_large_result_is_an_error(capsys):
    out = _run(
        "add big = power(10, 308);"
        " try { say variance([big, -big]); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "計算結果が大きすぎます" in out


# 📌 同名レシピ優先・予約語でないこと
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe median(list) { serve \"自前\"; }"
        " say median([1, 2, 3]);"
        " add mode = 5; say mode;",
        capsys,
    )

    assert out == "AURORA: 自前\nAURORA: 5\n"


# 📌 対話モードと CLI
def test_repl_statistics_and_help(capsys):
    lines = iter(
        ["say median([3, 1, 2]);", "say quartiles([1, 2, 3, 4]);",
         ":help", ":quit"]
    )
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "AURORA: 2\n" in out
    assert "AURORA: [1.75, 2.5, 3.25]\n" in out
    assert "median(list) で中央値" in out
    assert "percentile(list, 百分位)" in out


def test_cli_run_statistics(tmp_path):
    program = tmp_path / "stats.asl"
    program.write_text(
        "say median([8, 6, 9, 6]);\n"
        "say standard_deviation([2, 4, 4, 4, 5, 5, 7, 9]);\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "AURORA: 7.0\nAURORA: 2.0\n"
