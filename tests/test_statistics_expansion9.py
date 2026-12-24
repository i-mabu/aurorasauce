"""Phase 121 統計の拡充 9 のテスト（#121）。

frequency_table / mode_count / percentage_below /
percentage_above / percentage_between / trimmed_values /
winsorized_values / rolling_variance /
rolling_standard_deviation / rolling_range /
cumulative_variance / cumulative_standard_deviation /
hoover_index を確認する。元のリストは変えない。
"""

import subprocess
import sys
from pathlib import Path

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
    try:
        Evaluator().evaluate(_parse(source))
    except RuntimeError as caught:
        return str(caught)
    raise AssertionError("エラーになりませんでした")


# 📌 度数表と最頻値の個数
def test_frequency_table_and_mode_count(capsys):
    out = _run(
        "add scores = [8, 6, 8.0, 10, 6, 8];"
        " say frequency_table(scores);"
        " say mode_count(scores);"
        " say frequency_table([5]);"
        " say mode_count([1, 2, 3]);"
        " say scores;",
        capsys,
    )

    # 💡 1 と 1.0 は同じ値として数え、値の小さい順に返す。
    # 元の順は保たれる。
    assert out == (
        "AURORA: [[6, 2], [8, 3], [10, 1]]\n"
        "AURORA: 3\n"
        "AURORA: [[5, 1]]\n"
        "AURORA: 1\n"
        "AURORA: [8, 6, 8.0, 10, 6, 8]\n"
    )


# 📌 境界に対する割合
def test_percentages_against_bounds(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say percentage_below(scores, 8);"
        " say percentage_above(scores, 8);"
        " say percentage_between(scores, 6, 9);"
        " say percentage_between(scores, 8, 8);"
        " say percentage_below(scores, 3);"
        " say percentage_above(scores, 20);",
        capsys,
    )

    # 💡 境界と等しい値は小さい・大きいには数えず、
    # 範囲は両端を含む。
    assert out == (
        "AURORA: 37.5\n"
        "AURORA: 37.5\n"
        "AURORA: 62.5\n"
        "AURORA: 25.0\n"
        "AURORA: 0.0\n"
        "AURORA: 0.0\n"
    )


# 📌 両端を取り除いた値と寄せた値
def test_trimmed_and_winsorized_values(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say trimmed_values(scores, 25);"
        " say winsorized_values(scores, 25);"
        " say trimmed_values(scores, 0);"
        " say winsorized_values(scores, 0);"
        " say trimmed_values([1, 2, 3], 25);"
        " say scores;",
        capsys,
    )

    # 💡 切り取る・寄せる個数は割合から切り捨て。
    # trimmed_values は小さい順、winsorized_values は元の順。
    assert out == (
        "AURORA: [7, 8, 8, 9]\n"
        "AURORA: [7, 7, 8, 7, 9, 8, 9, 9]\n"
        "AURORA: [3, 6, 7, 8, 8, 9, 10, 20]\n"
        "AURORA: [3, 6, 8, 7, 9, 8, 10, 20]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [3, 6, 8, 7, 9, 8, 10, 20]\n"
    )


# 📌 窓をずらしたばらつき
def test_rolling_spread(capsys):
    out = _run(
        "say rolling_variance([2, 4, 6, 8], 2);"
        " say rolling_standard_deviation([2, 4, 6, 8], 2);"
        " say rolling_range([2, 9, 4, 8], 3);"
        " say rolling_variance([5, 5, 5], 3);"
        " say rolling_range([5], 1);",
        capsys,
    )

    # 💡 分散と標準偏差は母集団の値。範囲は最大 - 最小。
    assert out == (
        "AURORA: [1.0, 1.0, 1.0]\n"
        "AURORA: [1.0, 1.0, 1.0]\n"
        "AURORA: [7, 5]\n"
        "AURORA: [0.0]\n"
        "AURORA: [0]\n"
    )


# 📌 先頭からの累積のばらつき
def test_cumulative_spread(capsys):
    out = _run(
        "say cumulative_variance([2, 4, 6]);"
        " say cumulative_standard_deviation([2, 4, 6]);"
        " say cumulative_variance([7]);"
        " say cumulative_standard_deviation([7, 7]);",
        capsys,
    )

    # 💡 最初は 0 で、最後は全体の分散・標準偏差と一致する。
    assert out == (
        "AURORA: [0.0, 1.0, 2.6666666666666665]\n"
        "AURORA: [0.0, 1.0, 1.632993161855452]\n"
        "AURORA: [0.0]\n"
        "AURORA: [0.0, 0.0]\n"
    )


# 📌 均等にするために移す割合
def test_hoover_index(capsys):
    out = _run(
        "say hoover_index([30, 0, 10]);"
        " say hoover_index([10, 10, 10]);"
        " say hoover_index([0, 0, 10]);"
        " say hoover_index([5]);",
        capsys,
    )

    # 💡 均等なら 0、1 つに集まるほど 1 に近づく。
    assert out == (
        "AURORA: 0.41666666666666663\n"
        "AURORA: 0.0\n"
        "AURORA: 0.6666666666666667\n"
        "AURORA: 0.0\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
def test_statistics_expansion9_errors():
    cases = [
        ("say frequency_table([]);", "空のリスト"),
        ("say mode_count([1, \"a\"]);", "数値"),
        ("say percentage_below([1, 2], \"2\");", "有限の数値"),
        ("say percentage_above([1, true], 1);", "数値"),
        (
            "say percentage_between([1, 2], 2, 1);",
            "下限は上限以下",
        ),
        ("say trimmed_values([1, 2], 50);", "0 以上 50 未満"),
        (
            "say winsorized_values([1, 2], -1);",
            "0 以上 50 未満",
        ),
        ("say trimmed_values([1, 2], \"25\");", "有限の数値"),
        ("say rolling_variance([1, 2], 0);", "1 以上で要素数以下"),
        (
            "say rolling_standard_deviation([1, 2], 3);",
            "1 以上で要素数以下",
        ),
        ("say rolling_range([1, 2], 1.5);", "整数"),
        ("say cumulative_variance([]);", "空のリスト"),
        ("say hoover_index([0, 0]);", "正の数値"),
        ("say hoover_index([-1, 2]);", "0 以上"),
        ("say mode_count([1, 2], 3);", "引数"),
    ]
    for source, fragment in cases:
        message = _error(source)
        assert message.startswith("line 1:"), message
        assert fragment in message, message


# 📌 try / rescue で受け止められる
def test_statistics_expansion9_rescue(capsys):
    out = _run(
        "try { say percentage_between([1, 2], 2, 1); }"
        " rescue { say \"範囲が逆です\"; }",
        capsys,
    )

    assert out == "AURORA: 範囲が逆です\n"


# 📌 同名のレシピが優先される
def test_statistics_expansion9_recipe_priority(capsys):
    out = _run(
        "recipe hoover_index(values) { serve \"自前\"; }"
        " say hoover_index([1, 2]);",
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 対話モードの :help に説明が出る
def test_repl_help_lists_statistics_expansion9(capsys):
    lines = iter([":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "frequency_table" in out
    assert "percentage_between" in out
    assert "winsorized_values" in out
    assert "rolling_variance" in out
    assert "cumulative_standard_deviation" in out
    assert "hoover_index" in out


# 📌 サンプルが実行できる
def test_cli_runs_gauging_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/gauging.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 範囲が逆です\n" in result.stdout
