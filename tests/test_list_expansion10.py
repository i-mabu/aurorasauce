"""Phase 124 リストの拡充 10 のテスト（#124）。

抽出・変換・集計まわりを、字句解析から評価まで通して確認する。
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


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 要素の入れ替えと範囲の逆順
def test_swap_and_reverse_range(capsys):
    out = _run(
        "say swap_elements([10, 20, 30], 0, 2);"
        "say swap_elements([10, 20], 1, 1);"
        "say swap_elements([10, 20], 1.0, 0);"
        "say reverse_range([1, 2, 3, 4, 5], 1, 4);"
        "say reverse_range([1, 2, 3], 0, 3);"
        "say reverse_range([1, 2, 3], 1, 1);"
        "say reverse_range([], 0, 0);",
        capsys,
    )

    assert out == (
        "AURORA: [30, 20, 10]\n"
        "AURORA: [10, 20]\n"
        "AURORA: [20, 10]\n"
        "AURORA: [1, 4, 3, 2, 5]\n"
        "AURORA: [3, 2, 1]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: []\n"
    )


# 📌 中央の要素
def test_center_elements(capsys):
    out = _run(
        "say center_elements([1, 2, 3]);"
        "say center_elements([1, 2, 3, 4]);"
        "say center_elements([7]);"
        'say center_elements(["a", "b"]);',
        capsys,
    )

    assert out == (
        "AURORA: [2]\n"
        "AURORA: [2, 3]\n"
        "AURORA: [7]\n"
        'AURORA: ["a", "b"]\n'
    )


# 📌 逆転の件数
def test_count_inversions(capsys):
    out = _run(
        "say count_inversions([3, 1, 2]);"
        "say count_inversions([1, 2, 3]);"
        "say count_inversions([3, 2, 1]);"
        "say count_inversions([2, 2, 1]);"
        "say count_inversions([]);"
        'say count_inversions(["b", "a", "c"]);',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 3\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
    )


# 📌 単調な連続の抽出と切り分け
def test_monotonic_runs(capsys):
    out = _run(
        "say longest_ascending_run([1, 2, 2, 1, 3, 4]);"
        "say longest_descending_run([4, 3, 3, 1, 2]);"
        "say longest_ascending_run([3, 2, 1]);"
        "say longest_descending_run([1, 2, 3]);"
        "say longest_ascending_run([]);"
        "say split_ascending_runs([1, 3, 2, 2, 5]);"
        "say split_descending_runs([5, 3, 4, 4, 1]);"
        "say split_ascending_runs([]);"
        'say split_descending_runs(["c", "a", "b"]);',
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 2]\n"
        "AURORA: [4, 3, 3, 1]\n"
        "AURORA: [3]\n"
        "AURORA: [1]\n"
        "AURORA: []\n"
        "AURORA: [[1, 3], [2, 2, 5]]\n"
        "AURORA: [[5, 3], [4, 4, 1]]\n"
        "AURORA: []\n"
        'AURORA: [["c", "a"], ["b"]]\n'
    )


# 📌 隣り合う組の件数
def test_count_adjacent_pairs(capsys):
    out = _run(
        "say count_ascending_pairs([1, 3, 3, 2]);"
        "say count_descending_pairs([1, 3, 3, 2]);"
        "say count_equal_pairs([1, 3, 3, 2]);"
        "say count_ascending_pairs([]);"
        "say count_equal_pairs([1, 1.0, true, true]);"
        "say count_equal_pairs([[1], [1], [2]]);",
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
    )


# 📌 隣り合う数値の和と積
def test_adjacent_sums_and_products(capsys):
    out = _run(
        "say adjacent_sums([1, 2, 3]);"
        "say adjacent_products([2, 3, 4]);"
        "say adjacent_sums([7]);"
        "say adjacent_products([]);"
        "say adjacent_sums([1.5, 2, -1]);",
        capsys,
    )

    assert out == (
        "AURORA: [3, 5]\n"
        "AURORA: [6, 12]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [3.5, 1]\n"
    )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [3, 1, 2];"
        "say swap_elements(items, 0, 2);"
        "say reverse_range(items, 0, 3);"
        "say longest_ascending_run(items);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [2, 1, 3]\n"
        "AURORA: [2, 1, 3]\n"
        "AURORA: [1, 2]\n"
        "AURORA: [3, 1, 2]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe count_inversions(items) { serve count(items); }"
        "say count_inversions([3, 1, 2]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("swap_elements(1, 0, 0)", "swap_elements に渡せるのは"),
        (
            "swap_elements([1], 0, 1)",
            "swap_elements の位置 1 は範囲外です",
        ),
        (
            "swap_elements([], 0, 0)",
            "空のリストには swap_elements",
        ),
        ("reverse_range(1, 0, 0)", "reverse_range に渡せるのは"),
        (
            "reverse_range([1, 2], -1, 1)",
            "reverse_range の開始位置は 0 以上",
        ),
        (
            "reverse_range([1, 2], 2, 1)",
            "reverse_range の開始位置は終了位置以下",
        ),
        (
            "reverse_range([1, 2], 0, 3)",
            "reverse_range の終了位置 3 は範囲外です",
        ),
        (
            "reverse_range([1, 2], 0.5, 1)",
            "reverse_range の開始位置は整数",
        ),
        ("center_elements(1)", "center_elements に渡せるのは"),
        (
            "center_elements([])",
            "空のリストのcenter_elementsは",
        ),
        ("count_inversions(1)", "count_inversions に渡せるのは"),
        (
            'count_inversions([1, "a"])',
            "count_inversions できるのは",
        ),
        (
            "count_inversions([true, false])",
            "count_inversions できるのは",
        ),
        (
            "longest_ascending_run([[1], [2]])",
            "longest_ascending_run できるのは",
        ),
        (
            "longest_descending_run(1)",
            "longest_descending_run に渡せるのは",
        ),
        (
            'split_ascending_runs([1, "a"])',
            "split_ascending_runs できるのは",
        ),
        (
            "split_descending_runs(1)",
            "split_descending_runs に渡せるのは",
        ),
        (
            'count_ascending_pairs([1, "a"])',
            "count_ascending_pairs できるのは",
        ),
        (
            "count_descending_pairs(1)",
            "count_descending_pairs に渡せるのは",
        ),
        ("count_equal_pairs(1)", "count_equal_pairs に渡せるのは"),
        ("adjacent_sums(1)", "adjacent_sums に渡せるのは"),
        (
            'adjacent_sums([1, "a"])',
            "adjacent_sums できるのは数値だけ",
        ),
        (
            "adjacent_products([1, true])",
            "adjacent_products できるのは数値だけ",
        ),
    ],
)
def test_list_expansion10_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion10_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say center_elements([1], [2]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say swap_elements([1], 0);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion10(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "swap_elements" in out
    assert "count_inversions" in out
    assert "adjacent_products" in out
