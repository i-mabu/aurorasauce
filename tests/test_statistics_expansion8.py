"""Phase 110 統計の拡充 8 のテスト（#110）。

power_mean / contraharmonic_mean / interquartile_mean /
olympic_mean / octiles / interdecile_range / kelly_skewness /
moors_kurtosis / cumulative_frequencies / lorenz_curve /
kolmogorov_smirnov_statistic / wasserstein_distance /
common_language_effect_size を確認する。元のリストは変えない。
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


# 📌 べき平均と二乗和の平均
def test_power_and_contraharmonic_mean(capsys):
    out = _run(
        "say power_mean([2, 8], 1);"
        " say power_mean([2, 8], 0);"
        " say power_mean([2, 8], -1);"
        " say power_mean([0, 8], 2);"
        " say contraharmonic_mean([2, 8]);"
        " say contraharmonic_mean([5]);",
        capsys,
    )

    # 💡 指数 1 は相加平均、0 は幾何平均、-1 は調和平均。
    assert out == (
        "AURORA: 5.0\n"
        "AURORA: 4.0\n"
        "AURORA: 3.2\n"
        "AURORA: 5.656854249492381\n"
        "AURORA: 6.8\n"
        "AURORA: 5.0\n"
    )


# 📌 両端を取り除いた平均
def test_trimmed_center_means(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say interquartile_mean(scores);"
        " say olympic_mean(scores);"
        " say interquartile_mean([1, 2, 3]);"
        " say olympic_mean([1, 100, 2]);"
        " say scores;",
        capsys,
    )

    # 💡 中央の平均は両端 4 分の 1 ずつ、五輪平均は
    # 最小値と最大値を 1 つずつ取り除く。元の順は保たれる。
    assert out == (
        "AURORA: 8.0\n"
        "AURORA: 8.0\n"
        "AURORA: 2.0\n"
        "AURORA: 2.0\n"
        "AURORA: [3, 6, 8, 7, 9, 8, 10, 20]\n"
    )


# 📌 八分位数と中央 80% の幅
def test_octiles_and_interdecile_range(capsys):
    out = _run(
        "say octiles([1, 2, 3, 4, 5, 6, 7, 8]);"
        " say interdecile_range([3, 6, 8, 7, 9, 8, 10, 20]);"
        " say interdecile_range([7, 7]);",
        capsys,
    )

    assert out == (
        "AURORA: [1.875, 2.75, 3.625, 4.5, 5.375, 6.25, "
        "7.125]\n"
        "AURORA: 7.899999999999999\n"
        "AURORA: 0\n"
    )


# 📌 百分位数から求める歪みと尖り
def test_kelly_skewness_and_moors_kurtosis(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say kelly_skewness(scores);"
        " say moors_kurtosis(scores);"
        " say kelly_skewness([1, 2, 3, 4, 5]);",
        capsys,
    )

    # 💡 右に裾が長い並びでは歪みが正になる。
    assert out == (
        "AURORA: 0.26582278481012633\n"
        "AURORA: 1.95\n"
        "AURORA: 0.0\n"
    )


# 📌 累積割合とローレンツ曲線
def test_cumulative_frequencies_and_lorenz_curve(capsys):
    out = _run(
        "say cumulative_frequencies([8, 6, 8, 10]);"
        " say cumulative_frequencies([5]);"
        " say lorenz_curve([30, 0, 10]);"
        " say lorenz_curve([10, 10]);",
        capsys,
    )

    # 💡 累積割合の最後は 1。均等ならローレンツ曲線は
    # 対角線上の点になる。
    assert out == (
        "AURORA: [[6, 0.25], [8, 0.75], [10, 1.0]]\n"
        "AURORA: [[5, 1.0]]\n"
        "AURORA: [[0.0, 0.0], [0.3333333333333333, 0.0], "
        "[0.6666666666666666, 0.25], [1.0, 1.0]]\n"
        "AURORA: [[0.0, 0.0], [0.5, 0.5], [1.0, 1.0]]\n"
    )


# 📌 2 つの分布の距離
def test_distribution_distances(capsys):
    out = _run(
        "say kolmogorov_smirnov_statistic([1, 2, 3], "
        "[2, 3, 4]);"
        " say kolmogorov_smirnov_statistic([1, 2], [1, 2]);"
        " say wasserstein_distance([1, 2, 3], [2, 3, 4]);"
        " say wasserstein_distance([0], [10]);"
        " say wasserstein_distance([1, 2], [1, 2]);",
        capsys,
    )

    # 💡 同じ分布ならどちらも 0。1 点同士は値の差そのもの。
    assert out == (
        "AURORA: 0.33333333333333337\n"
        "AURORA: 0.0\n"
        "AURORA: 1.0\n"
        "AURORA: 10.0\n"
        "AURORA: 0.0\n"
    )


# 📌 大小の割合（共通言語効果量）
def test_common_language_effect_size(capsys):
    out = _run(
        "say common_language_effect_size([3, 4], [1, 2]);"
        " say common_language_effect_size([1, 2], [3, 4]);"
        " say common_language_effect_size([2, 2], [2, 3]);",
        capsys,
    )

    # 💡 同じ値は半分と数える。
    assert out == (
        "AURORA: 1.0\n" "AURORA: 0.0\n" "AURORA: 0.25\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
def test_statistics_expansion8_errors():
    cases = [
        ("say power_mean([], 2);", "空のリスト"),
        ("say power_mean([1, -2], 2);", "0 以上"),
        ("say power_mean([0, 2], 0);", "0 を含められません"),
        ("say power_mean([1, 2], \"2\");", "有限の数値"),
        ("say contraharmonic_mean([0, 0]);", "正の数値"),
        ("say contraharmonic_mean([-1, 2]);", "0 以上"),
        ("say olympic_mean([1, 2]);", "3 個以上"),
        ("say kelly_skewness([7, 7, 7]);", "求められません"),
        ("say moors_kurtosis([7, 7, 7]);", "求められません"),
        ("say lorenz_curve([0, 0]);", "正の数値"),
        ("say lorenz_curve([-1, 2]);", "0 以上"),
        (
            "say kolmogorov_smirnov_statistic([1], []);",
            "空のリスト",
        ),
        ("say wasserstein_distance([1, \"a\"], [1]);", "数値"),
        (
            "say common_language_effect_size([1], [true]);",
            "数値",
        ),
        ("say octiles([1, 2], 3);", "引数"),
    ]
    for source, fragment in cases:
        message = _error(source)
        assert message.startswith("line 1:"), message
        assert fragment in message, message


# 📌 try / rescue で受け止められる
def test_statistics_expansion8_rescue(capsys):
    out = _run(
        "try { say olympic_mean([1, 2]); }"
        " rescue { say \"足りません\"; }",
        capsys,
    )

    assert out == "AURORA: 足りません\n"


# 📌 同名のレシピが優先される
def test_statistics_expansion8_recipe_priority(capsys):
    out = _run(
        "recipe octiles(values) { serve \"自前\"; }"
        " say octiles([1, 2]);",
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 対話モードの :help に説明が出る
def test_repl_help_lists_statistics_expansion8(capsys):
    lines = iter([":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "power_mean" in out
    assert "lorenz_curve" in out
    assert "wasserstein_distance" in out
    assert "common_language_effect_size" in out


# 📌 サンプルが実行できる
def test_cli_runs_appraising_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/appraising.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 足りません\n" in result.stdout
