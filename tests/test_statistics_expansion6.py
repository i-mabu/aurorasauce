"""Phase 88 統計の拡充 6 のテスト（#88）。

cumulative_product / cumulative_maximum / cumulative_minimum /
successive_differences / bottom_share / relative_frequencies /
dot_product / euclidean_distance / manhattan_distance /
cosine_similarity / weighted_variance /
weighted_standard_deviation / glass_delta を確認する。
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


# 📌 累積の積・最大・最小と差分
def test_cumulative_and_differences(capsys):
    out = _run(
        "say cumulative_product([2, 3, 4]);"
        " say cumulative_product([5]);"
        " say cumulative_product([2, 0, 3]);"
        " say cumulative_maximum([3, 1, 4, 1, 5]);"
        " say cumulative_minimum([3, 1, 4, 1, 5]);"
        " say successive_differences([1, 4, 9, 16]);"
        " say successive_differences([7]);"
        " say successive_differences([5, 3]);",
        capsys,
    )

    # 💡 累積の最後は全体の積・最大・最小。差分は
    # 後ろから前を引いたもので、要素が 1 個なら空。
    assert out == (
        "AURORA: [2, 6, 24]\n"
        "AURORA: [5]\n"
        "AURORA: [2, 0, 0]\n"
        "AURORA: [3, 3, 4, 4, 5]\n"
        "AURORA: [3, 1, 1, 1, 1]\n"
        "AURORA: [3, 5, 7]\n"
        "AURORA: []\n"
        "AURORA: [-2]\n"
    )


# 📌 下位の割合と相対度数
def test_bottom_share_and_frequencies(capsys):
    out = _run(
        "say bottom_share([1, 2, 3, 4], 2);"
        " say bottom_share([1, 2, 3, 4], 4);"
        " say bottom_share([0, 0, 5], 2);"
        " say relative_frequencies([2, 1, 2, 3, 2]);"
        " say relative_frequencies([7, 7]);"
        " say relative_frequencies([1, 1.0, 2]);",
        capsys,
    )

    # 💡 下位の割合は全部数えれば 1。相対度数は値の
    # 小さい順の [値, 割合] で、割合の合計は 1。
    # 1 と 1.0 は同じ値として数える。
    assert out == (
        "AURORA: 0.3\n"
        "AURORA: 1.0\n"
        "AURORA: 0.0\n"
        "AURORA: [[1, 0.2], [2, 0.6], [3, 0.2]]\n"
        "AURORA: [[7, 1.0]]\n"
        "AURORA: [[1, 0.6666666666666666], "
        "[2, 0.3333333333333333]]\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say bottom_share([1, 2], 0);",
        "say bottom_share([1, 2], 3);",
        "say bottom_share([1, -2], 1);",
        "say bottom_share([0, 0], 1);",
        "say bottom_share([1, 2], 1.5);",
    ],
)
def test_bottom_share_errors(source):
    assert "line 1:" in _error(source)


# 📌 内積と距離、向きの近さ
def test_vector_statistics(capsys):
    out = _run(
        "say dot_product([1, 2, 3], [4, 5, 6]);"
        " say dot_product([1, 0], [0, 1]);"
        " say euclidean_distance([0, 0], [3, 4]);"
        " say euclidean_distance([1, 2], [1, 2]);"
        " say manhattan_distance([0, 0], [3, 4]);"
        " say manhattan_distance([1, -2], [-1, 2]);"
        " say cosine_similarity([1, 0], [1, 1]);"
        " say cosine_similarity([1, 2], [2, 4]);"
        " say cosine_similarity([1, 0], [-1, 0]);"
        " say cosine_similarity([1, 0], [0, 1]);",
        capsys,
    )

    # 💡 向きの近さは同じ向きで 1、逆向きで -1、
    # 直交すれば 0。
    assert out == (
        "AURORA: 32\n"
        "AURORA: 0\n"
        "AURORA: 5.0\n"
        "AURORA: 0.0\n"
        "AURORA: 7\n"
        "AURORA: 6\n"
        "AURORA: 0.7071067811865475\n"
        "AURORA: 1.0\n"
        "AURORA: -1.0\n"
        "AURORA: 0.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say dot_product([1, 2], [1]);",
        "say euclidean_distance([1], [1, 2]);",
        "say manhattan_distance([], []);",
        "say cosine_similarity([0, 0], [1, 1]);",
        "say cosine_similarity([1, 1], [0, 0]);",
        "say cosine_similarity([1], [1, 2]);",
    ],
)
def test_vector_errors(source):
    assert "line 1:" in _error(source)


# 📌 重み付き分散と標準偏差
def test_weighted_variance(capsys):
    out = _run(
        "say weighted_variance([1, 2, 3], [1, 1, 2]);"
        " say weighted_standard_deviation([1, 2, 3], [1, 1, 2]);"
        " say weighted_variance([1, 2, 3], [1, 1, 1]);"
        " say variance([1, 2, 3]);"
        " say weighted_variance([5, 5], [1, 3]);"
        " say weighted_variance([1, 2], [1, 0]);"
        " say weighted_variance("
        "[6, 8, 7, 9, 8, 10], [1, 1, 1, 1, 1, 2]);"
        " say weighted_standard_deviation("
        "[6, 8, 7, 9, 8, 10], [1, 1, 1, 1, 1, 2]);",
        capsys,
    )

    # 💡 重みが全部同じなら variance と一致する。
    # 重み 0 の値は数えない。末尾の 2 件は小数の合計の
    # 求め方で末尾の桁が変わる値で、Python の版に
    # よらず同じ表示になることを確かめる。
    assert out == (
        "AURORA: 0.6875\n"
        "AURORA: 0.82915619758885\n"
        "AURORA: 0.6666666666666666\n"
        "AURORA: 0.6666666666666666\n"
        "AURORA: 0.0\n"
        "AURORA: 0.0\n"
        "AURORA: 1.9183673469387756\n"
        "AURORA: 1.385051387833237\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say weighted_variance([1, 2], [1]);",
        "say weighted_variance([1, 2], [1, -1]);",
        "say weighted_variance([1, 2], [0, 0]);",
        "say weighted_standard_deviation([1, 2], [0, 0]);",
    ],
)
def test_weighted_variance_errors(source):
    assert "line 1:" in _error(source)


# 📌 対照群の標準偏差で割る効果量
def test_glass_delta(capsys):
    out = _run(
        "say glass_delta([9, 8, 10], [6, 8, 7]);"
        " say glass_delta([8], [6, 8, 7]);"
        " say glass_delta([6, 8, 7], [9, 8, 10]);"
        " say glass_delta([7, 7], [7, 7, 7]);",
        capsys,
    )

    # 💡 正なら 1 つ目の平均が大きく、1 つ目は要素が
    # 1 個でもよい。平均が同じで対照群にばらつきが
    # 無ければ 0。
    assert out == (
        "AURORA: 2.0\n"
        "AURORA: 1.0\n"
        "AURORA: -2.0\n"
        "AURORA: 0.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say glass_delta([9, 8], [7]);",
        "say glass_delta([9, 8], [7, 7]);",
        "say glass_delta([], [6, 8]);",
    ],
)
def test_glass_delta_errors(source):
    assert "line 1:" in _error(source)


# 📌 形の違う入力と元のリスト
@pytest.mark.parametrize(
    "source",
    [
        "say cumulative_product([]);",
        'say cumulative_maximum(["a"]);',
        "say relative_frequencies([true]);",
        "say successive_differences(5);",
        "say dot_product([1, 2]);",
        "say bottom_share([1, 2]);",
        "say weighted_variance([1, 2]);",
    ],
)
def test_statistics_expansion6_errors(source):
    assert "line 1:" in _error(source)


def test_keeps_original_order_and_try_rescue(capsys):
    out = _run(
        "add scores = [9, 1, 5];"
        " say cumulative_maximum(scores); say scores;"
        " try { say cosine_similarity([0, 0], [1, 1]); }"
        ' rescue problem { say "向きは決められません"; }',
        capsys,
    )

    assert out == (
        "AURORA: [9, 9, 9]\n"
        "AURORA: [9, 1, 5]\n"
        "AURORA: 向きは決められません\n"
    )


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe dot_product(a, b) { serve 99; }"
        " say dot_product([1, 2], [1, 2]);",
        capsys,
    )

    assert out == "AURORA: 99\n"


# 📌 対話モード
def test_repl_statistics_expansion6_and_help(capsys):
    from asl.cli import run_repl

    lines = iter(
        ["bottom_share([1, 2, 3, 4], 2)", ":help", ":quit"]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "\n0.3\n" in out
    assert "cumulative_product" in out
    assert "glass_delta" in out
