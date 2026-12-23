"""Phase 77 統計の拡充 5 のテスト（#77）。

cumulative_average / five_number_summary / quartile_deviation /
bowley_skewness / median_skewness / herfindahl_index /
simpson_diversity / top_share / kendall_tau / mann_whitney_u /
cliffs_delta / hedges_g / linear_predict を確認する。
元のリストは変えない。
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


# 📌 累積平均と五数要約
def test_cumulative_average_and_summary(capsys):
    out = _run(
        "say cumulative_average([2, 4, 9]);"
        " say cumulative_average([5]);"
        " say five_number_summary([1, 2, 3, 4, 5, 6, 7, 8]);"
        " say five_number_summary([7]);"
        " say quartile_deviation([1, 2, 3, 4, 5, 6, 7, 8]);"
        " say quartile_deviation([5, 5, 5]);",
        capsys,
    )

    # 💡 累積平均の最後は全体の平均。五数要約の四分位数は
    # quartiles と同じ線形補間で、四分位偏差はその差の半分。
    assert out == (
        "AURORA: [2.0, 3.0, 5.0]\n"
        "AURORA: [5.0]\n"
        "AURORA: [1, 2.75, 4.5, 6.25, 8]\n"
        "AURORA: [7, 7, 7, 7, 7]\n"
        "AURORA: 1.75\n"
        "AURORA: 0.0\n"
    )


# 📌 歪み
def test_skewness_measures(capsys):
    out = _run(
        "say bowley_skewness([1, 2, 4, 8, 16]);"
        " say bowley_skewness([1, 2, 3, 4, 5]);"
        " say bowley_skewness([16, 8, 4, 2, 1]);"
        " say median_skewness([1, 2, 3, 4, 10]);"
        " say median_skewness([1, 2, 3, 4, 5]);",
        capsys,
    )

    # 💡 どちらも正なら右に裾が長く、対称なら 0。
    # bowley_skewness は -1 から 1 の範囲に収まる。
    assert out == (
        "AURORA: 0.3333333333333333\n"
        "AURORA: 0.0\n"
        "AURORA: 0.3333333333333333\n"
        "AURORA: 0.9486832980505138\n"
        "AURORA: 0.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say bowley_skewness([5, 5, 5]);",
        "say bowley_skewness([1, 5, 5, 5, 9]);",
        "say median_skewness([5, 5, 5]);",
        "say median_skewness([5]);",
    ],
)
def test_skewness_errors(source):
    assert "line 1:" in _error(source)


# 📌 集中度と多様さ、上位の割合
def test_concentration(capsys):
    out = _run(
        "say herfindahl_index([1, 1, 1, 1]);"
        " say herfindahl_index([4, 0, 0]);"
        " say herfindahl_index([3, 1]);"
        " say simpson_diversity([1, 1]);"
        " say simpson_diversity([4, 0]);"
        " say top_share([1, 2, 3, 4], 2);"
        " say top_share([1, 2, 3, 4], 4);"
        " say top_share([0, 0, 5], 1);",
        capsys,
    )

    # 💡 集中度は均等なら要素数の逆数、1 つに集まれば 1。
    # 多様さはその逆で、1 つに集まれば 0。
    assert out == (
        "AURORA: 0.25\n"
        "AURORA: 1.0\n"
        "AURORA: 0.625\n"
        "AURORA: 0.5\n"
        "AURORA: 0.0\n"
        "AURORA: 0.7\n"
        "AURORA: 1.0\n"
        "AURORA: 1.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say herfindahl_index([1, -1]);",
        "say simpson_diversity([0, 0]);",
        "say top_share([1, 2], 0);",
        "say top_share([1, 2], 3);",
        "say top_share([1, 2], 1.5);",
        'say top_share([1, 2], "1");',
        "say top_share([0, 0], 1);",
        "say top_share([-1, 2], 1);",
    ],
)
def test_concentration_errors(source):
    assert "line 1:" in _error(source)


# 📌 順位相関（ケンドール）
def test_kendall_tau(capsys):
    out = _run(
        "say kendall_tau([1, 2, 3], [10, 20, 30]);"
        " say kendall_tau([1, 2, 3], [30, 20, 10]);"
        " say kendall_tau([1, 2, 2, 4], [1, 2, 3, 4]);"
        " say kendall_tau([1, 2, 3, 4], [1, 3, 2, 4]);",
        capsys,
    )

    # 💡 同点の組はそろったとも逆とも数えず、分母で割り引く。
    assert out == (
        "AURORA: 1.0\n"
        "AURORA: -1.0\n"
        "AURORA: 0.9128709291752769\n"
        "AURORA: 0.6666666666666666\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say kendall_tau([5, 5], [1, 2]);",
        "say kendall_tau([1, 2], [5, 5]);",
        "say kendall_tau([1], [2]);",
        "say kendall_tau([1, 2], [1, 2, 3]);",
        'say kendall_tau([1, 2], "x");',
    ],
)
def test_kendall_tau_errors(source):
    assert "line 1:" in _error(source)


# 📌 2 つの集まりの大小と補正した効果量
def test_group_rank_and_hedges(capsys):
    out = _run(
        "say mann_whitney_u([6, 7, 8], [1, 2, 3]);"
        " say mann_whitney_u([1, 2, 3], [6, 7, 8]);"
        " say mann_whitney_u([2, 3], [2, 4]);"
        " say cliffs_delta([6, 7, 8], [1, 2, 3]);"
        " say cliffs_delta([2, 3], [2, 4]);"
        " say cliffs_delta([5], [5]);"
        " say hedges_g([4, 5, 6], [1, 2, 3]);"
        " say hedges_g([5, 5], [5, 5, 5]);",
        capsys,
    )

    # 💡 同じ値の組み合わせは U では 0.5 と数え、cliffs_delta
    # ではどちらにも数えない。hedges_g は cohens_d より少し
    # 小さく、どちらも一定で平均が同じなら 0。
    assert out == (
        "AURORA: 9.0\n"
        "AURORA: 0.0\n"
        "AURORA: 1.5\n"
        "AURORA: 1.0\n"
        "AURORA: -0.25\n"
        "AURORA: 0.0\n"
        "AURORA: 2.4000000000000004\n"
        "AURORA: 0.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say mann_whitney_u([], [1]);",
        'say cliffs_delta([1], "x");',
        "say hedges_g([1], [2, 3]);",
        "say hedges_g([5, 5], [6, 6]);",
    ],
)
def test_group_rank_and_hedges_errors(source):
    assert "line 1:" in _error(source)


# 📌 回帰直線による予測
def test_linear_predict(capsys):
    out = _run(
        "say linear_predict([1, 2, 3], [3, 5, 7], 4);"
        " say linear_predict([1, 2, 3], [3, 5, 7], 0);"
        " say linear_predict([1, 2, 3], [5, 5, 5], 10);"
        " say linear_predict([1, 2, 3, 4], [1, 3, 2, 4], 5);",
        capsys,
    )

    # 💡 linear_slope / linear_intercept と同じ直線で予測する。
    # 縦軸が一定なら予測もその値。
    assert out == (
        "AURORA: 9.0\n"
        "AURORA: 1.0\n"
        "AURORA: 5.0\n"
        "AURORA: 4.5\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say linear_predict([5, 5], [1, 2], 3);",
        "say linear_predict([1], [2], 3);",
        "say linear_predict([1, 2], [1], 3);",
        'say linear_predict([1, 2], [1, 2], "3");',
        "say linear_predict([1, 2], [1, 2], true);",
    ],
)
def test_linear_predict_errors(source):
    assert "line 1:" in _error(source)


# 📌 形の違う入力と元のリスト
@pytest.mark.parametrize(
    "source",
    [
        "say cumulative_average([]);",
        'say five_number_summary(["a"]);',
        "say herfindahl_index([true]);",
        "say quartile_deviation(5);",
        "say kendall_tau([1, 2]);",
        "say linear_predict([1, 2], [1, 2]);",
        "say top_share([1, 2]);",
    ],
)
def test_statistics_expansion5_errors(source):
    assert "line 1:" in _error(source)


def test_keeps_original_order_and_try_rescue(capsys):
    out = _run(
        "add scores = [9, 1, 5];"
        " say five_number_summary(scores); say scores;"
        " try { say bowley_skewness([5, 5, 5]); }"
        ' rescue problem { say "まだありません"; }',
        capsys,
    )

    assert out == (
        "AURORA: [1, 3.0, 5, 7.0, 9]\n"
        "AURORA: [9, 1, 5]\n"
        "AURORA: まだありません\n"
    )


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe kendall_tau(a, b) { serve 99; }"
        " say kendall_tau([1, 2], [1, 2]);",
        capsys,
    )

    assert out == "AURORA: 99\n"


# 📌 対話モード
def test_repl_statistics_expansion5_and_help(capsys):
    from asl.cli import run_repl

    lines = iter(["top_share([1, 2, 3, 4], 2)", ":help", ":quit"])

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "\n0.7\n" in out
    assert "cumulative_average" in out
    assert "linear_predict" in out
