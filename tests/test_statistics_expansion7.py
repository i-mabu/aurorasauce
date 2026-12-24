"""Phase 99 統計の拡充 7 のテスト（#99）。

rolling_sum / rolling_minimum / rolling_maximum /
rolling_median / quantiles / min_max_normalize /
robust_z_scores / quartile_coefficient_of_dispersion /
mean_difference / weighted_median / chebyshev_distance /
minkowski_distance / theil_sen_slope / gamma_correlation
を確認する。元のリストは変えない。
"""

import pytest

from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _error(source: str) -> str:
    with pytest.raises(RuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    return str(caught.value)


# 📌 窓をずらした合計・最小・最大・中央値
def test_rolling(capsys):
    out = _run(
        "say rolling_sum([6, 8, 7, 9], 3);"
        " say rolling_sum([5], 1);"
        " say rolling_minimum([6, 8, 7, 9], 2);"
        " say rolling_maximum([6, 8, 7, 9], 2);"
        " say rolling_median([6, 8, 7, 9], 3);"
        " say rolling_median([1, 4], 2);"
        " say rolling_sum([1, 2, 3], 3);",
        capsys,
    )

    # 💡 結果の個数は要素数 - 窓の大きさ + 1。
    # 中央値は percentile と同じ線形補間。
    assert out == (
        "AURORA: [21, 24]\n"
        "AURORA: [5]\n"
        "AURORA: [6, 7, 7]\n"
        "AURORA: [8, 8, 9]\n"
        "AURORA: [7, 8]\n"
        "AURORA: [2.5]\n"
        "AURORA: [6]\n"
    )


# 📌 等分する境目と正規化・標準化
def test_quantiles_and_normalize(capsys):
    out = _run(
        "say quantiles([1, 2, 3, 4], 2);"
        " say quantiles([6, 8, 7, 9, 8, 10], 4);"
        " say quantiles([1, 2, 3], 3);"
        " say min_max_normalize([6, 8, 10]);"
        " say min_max_normalize([7, 7]);"
        " say robust_z_scores([1, 2, 3, 4, 5]);"
        " say robust_z_scores([7, 7, 7]);",
        capsys,
    )

    # 💡 2 等分は中央値だけ、4 等分は四分位数と同じ。
    # 一定の値だけの正規化と標準化は全部 0。
    assert out == (
        "AURORA: [2.5]\n"
        "AURORA: [7.25, 8, 8.75]\n"
        "AURORA: [1.6666666666666667, 2.3333333333333335]\n"
        "AURORA: [0.0, 0.5, 1.0]\n"
        "AURORA: [0.0, 0.0]\n"
        "AURORA: [-1.3489815189531904, -0.6744907594765952, "
        "0.0, 0.6744907594765952, 1.3489815189531904]\n"
        "AURORA: [0.0, 0.0, 0.0]\n"
    )


# 📌 四分位数の散らばり・平均差・重み付き中央値
def test_dispersion_and_weighted_median(capsys):
    out = _run(
        "say quartile_coefficient_of_dispersion"
        "([6, 8, 7, 9, 8, 10]);"
        " say quartile_coefficient_of_dispersion([0, 10]);"
        " say mean_difference([1, 2, 3]);"
        " say mean_difference([7, 7]);"
        " say mean_difference([5]);"
        " say weighted_median([1, 2, 3], [1, 1, 3]);"
        " say weighted_median([1, 2, 3, 4], [1, 1, 1, 1]);"
        " say weighted_median([3, 1, 2], [0, 1, 1]);",
        capsys,
    )

    # 💡 平均差は同じ要素同士の 0 も数えた組の平均。
    # 重み付き中央値は重みの半分へ初めて届いた値で、
    # 重み 0 の値はきっかけにならない。
    assert out == (
        "AURORA: 0.09375\n"
        "AURORA: 0.5\n"
        "AURORA: 0.8888888888888888\n"
        "AURORA: 0.0\n"
        "AURORA: 0.0\n"
        "AURORA: 3\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
    )


# 📌 距離・外れ値に強い傾き・順位相関
def test_distance_slope_and_gamma(capsys):
    out = _run(
        "say chebyshev_distance([9, 8, 10], [6, 8, 7]);"
        " say chebyshev_distance([1, 1], [1, 1]);"
        " say minkowski_distance([0, 0], [3, 4], 1);"
        " say minkowski_distance([0, 0], [3, 4], 2);"
        " say minkowski_distance([1, 1], [1, 1], 3);"
        " say theil_sen_slope([1, 2, 3], [2, 4, 6]);"
        " say theil_sen_slope([1, 1, 2], [5, 9, 4]);"
        " say gamma_correlation([1, 2, 3], [1, 2, 3]);"
        " say gamma_correlation([1, 2, 3], [3, 2, 1]);"
        " say gamma_correlation([1, 2, 3, 4], [2, 1, 4, 3]);"
        " say gamma_correlation([1, 1, 2], [1, 2, 3]);",
        capsys,
    )

    # 💡 指数 1 はマンハッタン距離、2 は直線距離と一致。
    # ガンマは同点の組を数えない。
    assert out == (
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 7.0\n"
        "AURORA: 5.0\n"
        "AURORA: 0.0\n"
        "AURORA: 2.0\n"
        "AURORA: -3.0\n"
        "AURORA: 1.0\n"
        "AURORA: -1.0\n"
        "AURORA: 0.3333333333333333\n"
        "AURORA: 1.0\n"
    )


# 📌 元のリストは変えず、同名レシピが優先される
def test_original_unchanged_and_recipe_priority(capsys):
    out = _run(
        "add scores = [3, 1, 2];"
        " say rolling_median(scores, 2);"
        " say quantiles(scores, 2);"
        " say min_max_normalize(scores);"
        " say scores;"
        " recipe rolling_sum(list, window) {"
        " serve 99; }"
        " say rolling_sum(scores, 2);",
        capsys,
    )

    assert out == (
        "AURORA: [2.0, 1.5]\n"
        "AURORA: [2]\n"
        "AURORA: [1.0, 0.0, 0.5]\n"
        "AURORA: [3, 1, 2]\n"
        "AURORA: 99\n"
    )


# 📌 形の違う入力は行番号付きの日本語エラー
def test_errors():
    cases = [
        ("say rolling_sum([1, 2], 0);", "窓の大きさは"),
        ("say rolling_minimum([1, 2], 3);", "窓の大きさは"),
        ("say rolling_median([1, 2], 1.5);", "整数"),
        ("say quantiles([1, 2], 1);", "分ける数は"),
        ("say quantiles([1, 2], 10001);", "分ける数は"),
        ("say min_max_normalize([]);", "空のリスト"),
        ("say robust_z_scores([1, 1, 1, 2]);", "中央絶対偏差が 0"),
        (
            "say quartile_coefficient_of_dispersion([-1, 2]);",
            "0 以上の数値だけ",
        ),
        (
            "say quartile_coefficient_of_dispersion([0, 0, 0]);",
            "どちらも 0",
        ),
        ("say weighted_median([1, 2], [1]);", "同じ長さ"),
        ("say weighted_median([1, 2], [1, -1]);", "0 以上の数値"),
        ("say weighted_median([1, 2], [0, 0]);", "重みの合計は"),
        (
            "say chebyshev_distance([1, 2], [1]);",
            "同じ長さ",
        ),
        (
            "say minkowski_distance([1], [1, 2], 2);",
            "同じ長さ",
        ),
        ("say minkowski_distance([1], [2], 0.5);", "指数は"),
        ("say minkowski_distance([1], [2], \"2\");", "指数は"),
        ("say theil_sen_slope([1], [2]);", "2 個以上"),
        (
            "say theil_sen_slope([1, 1], [2, 3]);",
            "横軸にした",
        ),
        ("say gamma_correlation([1], [2]);", "2 個以上"),
        (
            "say gamma_correlation([1, 1], [2, 3]);",
            "同点でない組の無い",
        ),
        ("say rolling_sum([1, \"a\"], 1);", "数値だけ"),
        ("say quantiles([1, 2]);", "rolling_sum"),
    ]
    for source, fragment in cases[:-1]:
        message = _error(source)
        assert "line 1:" in message, source
        assert fragment in message, (source, message)

    # 💡 引数の個数違いも行番号付きで知らせる。
    message = _error(cases[-1][0])
    assert "line 1:" in message
