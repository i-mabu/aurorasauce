"""Phase 66 統計の拡充 4 のテスト（#66）。

moving_average / exponential_moving_average / linear_slope /
linear_intercept / r_squared / spearman_correlation /
gini_coefficient / shannon_entropy / standard_error /
pooled_standard_deviation / cohens_d / dense_ranks /
competition_ranks を確認する。元のリストは変えない。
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


# 📌 移動平均
def test_moving_averages(capsys):
    out = _run(
        "say moving_average([1, 2, 3, 4], 2);"
        " say moving_average([1, 2, 3], 3);"
        " say moving_average([5], 1);"
        " say exponential_moving_average([10, 20, 30], 0.5);"
        " say exponential_moving_average([10, 20], 1);"
        " say exponential_moving_average([7], 0.25);",
        capsys,
    )

    # 💡 移動平均の個数は要素数 - 窓の大きさ + 1。指数移動
    # 平均は最初の値をそのまま使い、重み 1 なら元の並び。
    assert out == (
        "AURORA: [1.5, 2.5, 3.5]\n"
        "AURORA: [2.0]\n"
        "AURORA: [5.0]\n"
        "AURORA: [10.0, 15.0, 22.5]\n"
        "AURORA: [10.0, 20.0]\n"
        "AURORA: [7.0]\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say moving_average([1, 2], 0);",
        "say moving_average([1, 2], 3);",
        "say moving_average([1, 2], 1.5);",
        'say moving_average([1, 2], "2");',
        "say moving_average([1, 2], true);",
    ],
)
def test_moving_average_rejects_bad_window(source):
    assert "moving_average の窓の大きさ" in _error(source)


@pytest.mark.parametrize(
    "source",
    [
        "say exponential_moving_average([1, 2], 0);",
        "say exponential_moving_average([1, 2], 1.5);",
        'say exponential_moving_average([1, 2], "0.5");',
        "say exponential_moving_average([1, 2], true);",
    ],
)
def test_exponential_moving_average_rejects_bad_weight(source):
    assert "exponential_moving_average の重み" in _error(source)


# 📌 回帰直線と当てはまり
def test_regression(capsys):
    out = _run(
        "say linear_slope([1, 2, 3], [2, 4, 6]);"
        " say linear_slope([1, 2, 3], [6, 4, 2]);"
        " say linear_intercept([1, 2, 3], [3, 5, 7]);"
        " say linear_slope([1, 2, 3], [5, 5, 5]);"
        " say r_squared([1, 2, 3], [2, 4, 6]);"
        " say r_squared([1, 2, 3, 4], [1, 3, 2, 4]);"
        " say r_squared([1, 2, 3], [5, 5, 5]);",
        capsys,
    )

    # 💡 縦軸が一定なら傾きは 0 で、直線はその値にぴったり
    # 重なるため当てはまりは 1。
    assert out == (
        "AURORA: 2.0\n"
        "AURORA: -2.0\n"
        "AURORA: 1.0\n"
        "AURORA: 0.0\n"
        "AURORA: 1.0\n"
        "AURORA: 0.64\n"
        "AURORA: 1.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say linear_slope([5, 5, 5], [1, 2, 3]);",
        "say linear_intercept([5, 5], [1, 2]);",
        "say r_squared([5, 5], [1, 2]);",
        "say linear_slope([1], [2]);",
        "say linear_slope([1, 2], [1]);",
        'say linear_slope([1, 2], "x");',
    ],
)
def test_regression_errors(source):
    assert "line 1:" in _error(source)


# 📌 順位相関
def test_spearman_correlation(capsys):
    out = _run(
        "say spearman_correlation([1, 2, 3], [10, 20, 30]);"
        " say spearman_correlation([1, 2, 3], [30, 20, 10]);"
        " say spearman_correlation([1, 2, 2, 4], [1, 2, 3, 4]);",
        capsys,
    )

    # 💡 同点は占める順位の平均に直してから相関を求める。
    assert out == (
        "AURORA: 1.0\n"
        "AURORA: -1.0\n"
        "AURORA: 0.9486832980505138\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say spearman_correlation([5, 5], [1, 2]);",
        "say spearman_correlation([1, 2], [5, 5]);",
        "say spearman_correlation([1], [2]);",
        "say spearman_correlation([1, 2], [1, 2, 3]);",
    ],
)
def test_spearman_errors(source):
    assert "line 1:" in _error(source)


# 📌 分布の偏りと散らばり
def test_gini_and_entropy(capsys):
    out = _run(
        "say gini_coefficient([5, 5, 5]);"
        " say gini_coefficient([0, 0, 0, 10]);"
        " say gini_coefficient([0, 0]);"
        " say gini_coefficient([1, 2, 3, 4]);"
        " say shannon_entropy([1, 1]);"
        " say shannon_entropy([1, 1, 1, 1]);"
        " say shannon_entropy([4, 0, 0]);"
        " say shannon_entropy([3, 1]);",
        capsys,
    )

    # 💡 ジニ係数は全部同じ・全部 0 なら 0。エントロピーは
    # ビット単位で、0 の要素は数えない。
    assert out == (
        "AURORA: 0.0\n"
        "AURORA: 0.75\n"
        "AURORA: 0.0\n"
        "AURORA: 0.25\n"
        "AURORA: 1.0\n"
        "AURORA: 2.0\n"
        "AURORA: 0.0\n"
        "AURORA: 0.8112781244591328\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say gini_coefficient([1, -1]);",
        "say shannon_entropy([1, -1]);",
        "say shannon_entropy([0, 0]);",
        "say gini_coefficient([]);",
        'say shannon_entropy(["a"]);',
    ],
)
def test_gini_and_entropy_errors(source):
    assert "line 1:" in _error(source)


# 📌 標準誤差と 2 つの集まりの比較
def test_standard_error_and_pooled(capsys):
    out = _run(
        "say standard_error([2, 4, 4, 4, 5, 5, 7, 9]);"
        " say standard_error([5, 5, 5]);"
        " say pooled_standard_deviation([1, 2, 3], [4, 5, 6]);"
        " say pooled_standard_deviation([1, 3], [10, 10, 10]);"
        " say cohens_d([4, 5, 6], [1, 2, 3]);"
        " say cohens_d([1, 2, 3], [4, 5, 6]);"
        " say cohens_d([5, 5], [5, 5, 5]);",
        capsys,
    )

    # 💡 効果量は 1 つ目の平均が大きいと正。どちらも一定で
    # 平均が同じなら差が無いので 0。長さは違っていてもよい。
    assert out == (
        "AURORA: 0.7559289460184544\n"
        "AURORA: 0.0\n"
        "AURORA: 1.0\n"
        "AURORA: 0.816496580927726\n"
        "AURORA: 3.0\n"
        "AURORA: -3.0\n"
        "AURORA: 0.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say standard_error([5]);",
        "say pooled_standard_deviation([1], [2, 3]);",
        "say pooled_standard_deviation([1, 2], [3]);",
        "say cohens_d([5, 5], [6, 6]);",
        'say cohens_d([1, 2], "x");',
    ],
)
def test_standard_error_and_pooled_errors(source):
    assert "line 1:" in _error(source)


# 📌 同点の順位
def test_dense_and_competition_ranks(capsys):
    out = _run(
        "say dense_ranks([10, 20, 20, 30, 20]);"
        " say competition_ranks([10, 20, 20, 30, 20]);"
        " say dense_ranks([5, 5, 5]);"
        " say competition_ranks([5, 5, 5]);"
        " say dense_ranks([30, 10, 20]);"
        " say competition_ranks([7]);",
        capsys,
    )

    # 💡 dense_ranks は同点の次も 1 つだけ進み、
    # competition_ranks は同点の人数分だけ次が飛ぶ。
    assert out == (
        "AURORA: [1, 2, 2, 3, 2]\n"
        "AURORA: [1, 2, 2, 5, 2]\n"
        "AURORA: [1, 1, 1]\n"
        "AURORA: [1, 1, 1]\n"
        "AURORA: [3, 1, 2]\n"
        "AURORA: [1]\n"
    )


# 📌 形の違う入力と元のリスト
@pytest.mark.parametrize(
    "source",
    [
        "say moving_average([], 1);",
        'say dense_ranks(["a"]);',
        "say gini_coefficient([true]);",
        "say standard_error(5);",
        "say dense_ranks([1, 2], [3]);",
        "say cohens_d([1, 2]);",
    ],
)
def test_statistics_expansion4_errors(source):
    assert "line 1:" in _error(source)


def test_keeps_original_order_and_try_rescue(capsys):
    out = _run(
        "add scores = [9, 1, 5];"
        " say dense_ranks(scores); say scores;"
        " try { say linear_slope([5, 5], [1, 2]); }"
        ' rescue problem { say "まだありません"; }',
        capsys,
    )

    assert out == (
        "AURORA: [3, 1, 2]\n"
        "AURORA: [9, 1, 5]\n"
        "AURORA: まだありません\n"
    )


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe moving_average(list, window) { serve 99; }"
        " say moving_average([1, 2], 1);",
        capsys,
    )

    assert out == "AURORA: 99\n"


# 📌 対話モード
def test_repl_statistics_expansion4_and_help(capsys):
    from asl.cli import run_repl

    lines = iter(["dense_ranks([10, 20, 20])", ":help", ":quit"])

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "\n[1, 2, 2]\n" in out
    assert "moving_average" in out
    assert "competition_ranks" in out
