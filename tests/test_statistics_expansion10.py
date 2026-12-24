"""Phase 132 統計の拡充 10 のテスト（#132）。

atkinson_index / theil_index / palma_ratio /
percentile_ratio / relative_mean_deviation /
index_of_dispersion / pearson_mode_skewness /
hodges_lehmann_estimator / shorth_mean /
autocorrelation / durbin_watson_statistic /
weighted_moving_average / cumulative_median を確認する。
元のリストは変えない。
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


# 📌 不平等の指数
def test_inequality_indices(capsys):
    out = _run(
        "add incomes = [40, 10, 30, 20];"
        " say atkinson_index(incomes, 0);"
        " say atkinson_index(incomes, 0.5);"
        " say atkinson_index(incomes, 1);"
        " say atkinson_index([0, 10, 20], 1);"
        " say atkinson_index([0, 10, 20], 2);"
        " say theil_index(incomes);"
        " say theil_index([5, 5, 5]);"
        " say palma_ratio(incomes);"
        " say palma_ratio([5, 5, 5, 5]);"
        " say incomes;",
        capsys,
    )

    # 💡 全部同じならアトキンソン指数とタイル指数は 0、
    # パルマ比は 0.25。元の順は保たれる。
    assert out == (
        "AURORA: 0.0\n"
        "AURORA: 0.055585857369545355\n"
        "AURORA: 0.11465446423974268\n"
        "AURORA: 1.0\n"
        "AURORA: 1.0\n"
        "AURORA: 0.1064401352862232\n"
        "AURORA: 0.0\n"
        "AURORA: 0.7272727272727273\n"
        "AURORA: 0.25\n"
        "AURORA: [40, 10, 30, 20]\n"
    )


# 📌 百分位数の比と相対的なばらつき
def test_percentile_ratio_and_relative_spread(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say percentile_ratio(scores, 90, 10);"
        " say percentile_ratio(scores, 50, 50);"
        " say relative_mean_deviation(scores);"
        " say relative_mean_deviation([-10, -20]);"
        " say index_of_dispersion([2, 4, 6]);"
        " say index_of_dispersion([5, 5]);",
        capsys,
    )

    assert out == (
        "AURORA: 2.549019607843137\n"
        "AURORA: 1.0\n"
        "AURORA: 0.3485915492957746\n"
        "AURORA: 0.3333333333333333\n"
        "AURORA: 0.6666666666666666\n"
        "AURORA: 0.0\n"
    )


# 📌 平均と最頻値の差による歪み
def test_pearson_mode_skewness(capsys):
    out = _run(
        "say pearson_mode_skewness([3, 6, 8, 7, 9, 8, 10, 20]);"
        " say pearson_mode_skewness([1, 1, 2, 3]);",
        capsys,
    )

    assert out == (
        "AURORA: 0.18822917985901572\n"
        "AURORA: 0.9045340337332909\n"
    )


# 📌 外れ値に強い代表値
def test_robust_location_estimators(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say hodges_lehmann_estimator(scores);"
        " say hodges_lehmann_estimator([5]);"
        " say shorth_mean(scores);"
        " say shorth_mean([5]);"
        " say shorth_mean([1, 2, 100, 101]);"
        " say scores;",
        capsys,
    )

    # 💡 shorth_mean は半分より 1 個多い値が入る
    # 最も短い区間の平均で、同点なら小さい側を使う。
    assert out == (
        "AURORA: 8.0\n"
        "AURORA: 5.0\n"
        "AURORA: 7.6\n"
        "AURORA: 5.0\n"
        "AURORA: 34.333333333333336\n"
        "AURORA: [3, 6, 8, 7, 9, 8, 10, 20]\n"
    )


# 📌 並びの関係
def test_serial_dependence(capsys):
    out = _run(
        "say autocorrelation([2, 4, 6, 8], 1);"
        " say autocorrelation([2, 4, 6, 8], 2);"
        " say autocorrelation([1, 3, 1, 3], 1);"
        " say durbin_watson_statistic([2, 4, 6, 8]);"
        " say durbin_watson_statistic([1, 3, 1, 3]);",
        capsys,
    )

    assert out == (
        "AURORA: 0.25\n"
        "AURORA: -0.3\n"
        "AURORA: -0.75\n"
        "AURORA: 0.6\n"
        "AURORA: 3.0\n"
    )


# 📌 重み付き移動平均と累積中央値
def test_weighted_moving_average_and_cumulative_median(capsys):
    out = _run(
        "say weighted_moving_average([2, 4, 6, 8], 3);"
        " say weighted_moving_average([2, 4, 6], 1);"
        " say weighted_moving_average([2, 4, 6], 3);"
        " say cumulative_median([3, 6, 8, 7, 9, 8, 10, 20]);"
        " say cumulative_median([7]);",
        capsys,
    )

    # 💡 窓の中では新しい値ほど重みが大きい。
    # 累積中央値の最後は全体の中央値と一致する。
    assert out == (
        "AURORA: [4.666666666666667, 6.666666666666667]\n"
        "AURORA: [2.0, 4.0, 6.0]\n"
        "AURORA: [4.666666666666667]\n"
        "AURORA: [3, 4.5, 6, 6.5, 7, 7.5, 8, 8]\n"
        "AURORA: [7]\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
def test_statistics_expansion10_errors():
    cases = [
        ("say atkinson_index([], 0.5);", "空のリスト"),
        ("say atkinson_index([-1, 2], 0.5);", "0 以上"),
        ("say atkinson_index([0, 0], 0.5);", "正の数値"),
        ("say atkinson_index([1, 2], -1);", "0 以上"),
        ("say atkinson_index([1, 2], \"1\");", "有限の数値"),
        ("say theil_index([0, 0]);", "正の数値"),
        ("say palma_ratio([0, 0, 0, 10]);", "下位 40%"),
        ("say percentile_ratio([1, 2], 101, 10);", "0 から 100"),
        ("say percentile_ratio([1, 2], 10, 90);", "高い側"),
        ("say percentile_ratio([-1, 1], 90, 50);", "0 の"),
        (
            "say relative_mean_deviation([-1, 1]);",
            "平均が 0",
        ),
        ("say index_of_dispersion([-1, 2]);", "0 以上"),
        (
            "say pearson_mode_skewness([5, 5]);",
            "一定の値だけ",
        ),
        ("say autocorrelation([5], 1);", "2 個以上"),
        ("say autocorrelation([1, 2], 0);", "1 以上で要素数未満"),
        ("say autocorrelation([1, 2], 2);", "1 以上で要素数未満"),
        ("say autocorrelation([1, 2], 1.5);", "整数"),
        (
            "say durbin_watson_statistic([5, 5]);",
            "一定の値だけ",
        ),
        (
            "say weighted_moving_average([1, 2], 3);",
            "1 以上で要素数以下",
        ),
        ("say cumulative_median([]);", "空のリスト"),
        ("say theil_index([1, 2], 3);", "引数"),
    ]
    for source, fragment in cases:
        message = _error(source)
        assert message.startswith("line 1:"), message
        assert fragment in message, message


# 📌 try / rescue で受け止められる
def test_statistics_expansion10_rescue(capsys):
    out = _run(
        "try { say atkinson_index([10, 20], -1); }"
        " rescue { say \"不平等回避度は 0 以上です\"; }",
        capsys,
    )

    assert out == "AURORA: 不平等回避度は 0 以上です\n"


# 📌 同名のレシピが優先される
def test_statistics_expansion10_recipe_priority(capsys):
    out = _run(
        "recipe theil_index(values) { serve \"自前\"; }"
        " say theil_index([1, 2]);",
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 対話モードの :help に説明が出る
def test_repl_help_lists_statistics_expansion10(capsys):
    lines = iter([":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "atkinson_index" in out
    assert "palma_ratio" in out
    assert "percentile_ratio" in out
    assert "hodges_lehmann_estimator" in out
    assert "autocorrelation" in out
    assert "weighted_moving_average" in out
    assert "cumulative_median" in out


# 📌 サンプルが実行できる
def test_cli_runs_assessing_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/assessing.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 不平等回避度は 0 以上です\n" in result.stdout
