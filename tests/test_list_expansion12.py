"""Phase 146 リストの拡充 12 のテスト（#146）。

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


# 📌 3 等分
def test_thirds(capsys):
    out = _run(
        "say first_third([1, 2, 3, 4, 5, 6, 7]);"
        "say middle_third([1, 2, 3, 4, 5, 6, 7]);"
        "say last_third([1, 2, 3, 4, 5, 6, 7]);"
        "say first_third([1, 2, 3, 4, 5, 6, 7, 8]);"
        "say middle_third([1, 2, 3, 4, 5, 6, 7, 8]);"
        "say last_third([1, 2, 3, 4, 5, 6, 7, 8]);"
        "say first_third([1, 2]);"
        "say middle_third([1, 2]);"
        "say last_third([1, 2]);"
        "say first_third([7]);"
        "say middle_third([7]);"
        "say last_third([]);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 3]\n"
        "AURORA: [4, 5]\n"
        "AURORA: [6, 7]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [4, 5, 6]\n"
        "AURORA: [7, 8]\n"
        "AURORA: [1]\n"
        "AURORA: [2]\n"
        "AURORA: []\n"
        "AURORA: [7]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 小さい・大きい要素の取り除き
def test_drop_smallest_and_largest(capsys):
    out = _run(
        "say drop_smallest([3, 1, 4, 1, 5], 2);"
        "say drop_largest([3, 1, 4, 1, 5], 2);"
        "say drop_smallest([2, 1, 1], 1);"
        "say drop_largest([2, 2, 1], 1);"
        "say drop_smallest([3, 1, 2], 0);"
        "say drop_largest([3, 1, 2], 3);"
        "say drop_smallest([], 0);"
        'say drop_largest(["a", "c", "b"], 1);',
        capsys,
    )

    assert out == (
        "AURORA: [3, 4, 5]\n"
        "AURORA: [3, 1, 1]\n"
        "AURORA: [2, 1]\n"
        "AURORA: [2, 1]\n"
        "AURORA: [3, 1, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["a", "b"]\n'
    )


# 📌 小さい・大きい要素の保持
def test_keep_smallest_and_largest(capsys):
    out = _run(
        "say keep_smallest([3, 1, 4, 1, 5], 3);"
        "say keep_largest([3, 1, 4, 1, 5], 3);"
        "say keep_smallest([3, 1, 2], 0);"
        "say keep_largest([3, 1, 2], 3);"
        "say keep_smallest([], 0);"
        'say keep_largest(["a", "c", "b"], 2);'
        "say keep_smallest([1.5, 2, -1], 2);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 1, 3]\n"
        "AURORA: [5, 4, 3]\n"
        "AURORA: []\n"
        "AURORA: [3, 2, 1]\n"
        "AURORA: []\n"
        'AURORA: ["c", "b"]\n'
        "AURORA: [-1, 1.5]\n"
    )


# 📌 隣り合う数値の絶対差
def test_adjacent_absolute_differences(capsys):
    out = _run(
        "say adjacent_absolute_differences([2, 6, 3, 3]);"
        "say adjacent_absolute_differences([-1, 2, -3]);"
        "say adjacent_absolute_differences([7]);"
        "say adjacent_absolute_differences([]);",
        capsys,
    )

    assert out == (
        "AURORA: [4, 3, 0]\n"
        "AURORA: [3, 5]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 境界より上・下の件数
def test_count_above_and_below_value(capsys):
    out = _run(
        "say count_above_value([1, 2, 3, 4], 2);"
        "say count_below_value([1, 2, 3, 4], 3);"
        "say count_above_value([1, 2], 2);"
        "say count_below_value([], 2);"
        'say count_above_value(["a", "c", "e"], "c");'
        'say count_below_value([], "c");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
    )


# 📌 範囲内の位置と要素
def test_indices_and_elements_between(capsys):
    out = _run(
        "say indices_between([5, 1, 3, 2, 4], 2, 4);"
        "say elements_between([5, 1, 3, 2, 4], 2, 4);"
        "say indices_between([1, 2, 3], 5, 9);"
        "say elements_between([], 1, 9);"
        'say indices_between(["a", "c", "e"], "b", "e");'
        'say elements_between([], "a", "z");',
        capsys,
    )

    assert out == (
        "AURORA: [2, 3, 4]\n"
        "AURORA: [3, 2, 4]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [1, 2]\n"
        "AURORA: []\n"
    )


# 📌 範囲の降順の並び替え
def test_reverse_sort_range(capsys):
    out = _run(
        "say reverse_sort_range([9, 3, 1, 2, 8], 1, 4);"
        "say reverse_sort_range([3, 1, 2], 0, 3);"
        "say reverse_sort_range([3, 1, 2], 1, 1);"
        'say reverse_sort_range(["x", "a", "c", "y"], 1, 3);'
        "say reverse_sort_range([], 0, 0);",
        capsys,
    )

    assert out == (
        "AURORA: [9, 3, 2, 1, 8]\n"
        "AURORA: [3, 2, 1]\n"
        "AURORA: [3, 1, 2]\n"
        'AURORA: ["x", "c", "a", "y"]\n'
        "AURORA: []\n"
    )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [3, 1, 2];"
        "say first_third(items);"
        "say drop_smallest(items, 1);"
        "say keep_largest(items, 2);"
        "say reverse_sort_range(items, 0, 3);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [3]\n"
        "AURORA: [3, 2]\n"
        "AURORA: [3, 2]\n"
        "AURORA: [3, 2, 1]\n"
        "AURORA: [3, 1, 2]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe first_third(items) { serve count(items); }"
        "say first_third([1, 2, 3]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("first_third(1)", "first_third に渡せるのは"),
        ("middle_third(1)", "middle_third に渡せるのは"),
        ("last_third(1)", "last_third に渡せるのは"),
        ("drop_smallest(1, 1)", "drop_smallest に渡せるのは"),
        (
            'drop_smallest([1, "a"], 1)',
            "drop_smallest できるのは",
        ),
        (
            "drop_smallest([1, 2], -1)",
            "drop_smallest の個数は 0 から 2 まで",
        ),
        (
            "drop_largest([1, 2], 3)",
            "drop_largest の個数は 0 から 2 まで",
        ),
        (
            "keep_smallest([1, 2], 0.5)",
            "keep_smallest の個数は整数",
        ),
        (
            "keep_largest([true, false], 1)",
            "keep_largest できるのは",
        ),
        (
            "adjacent_absolute_differences(1)",
            "adjacent_absolute_differences に渡せるのは",
        ),
        (
            'adjacent_absolute_differences([1, "a"])',
            "adjacent_absolute_differences できるのは数値だけ",
        ),
        (
            "adjacent_absolute_differences([1, true])",
            "adjacent_absolute_differences できるのは数値だけ",
        ),
        (
            "count_above_value(1, 1)",
            "count_above_value に渡せるのは",
        ),
        (
            'count_above_value([1, 2], "a")',
            "count_above_value の境界は",
        ),
        (
            "count_below_value([1, 2], true)",
            "count_below_value の境界は",
        ),
        (
            'count_below_value([1, "a"], 1)',
            "count_below_value できるのは",
        ),
        (
            "indices_between(1, 1, 2)",
            "indices_between に渡せるのは",
        ),
        (
            'indices_between([1, 2], "a", "z")',
            "indices_between の下限と上限は",
        ),
        (
            "indices_between([1, 2], 3, 2)",
            "indices_between の下限は上限以下",
        ),
        (
            "elements_between([1, 2], 3, 2)",
            "elements_between の下限は上限以下",
        ),
        (
            'elements_between([1, "a"], 1, 2)',
            "elements_between できるのは",
        ),
        (
            "reverse_sort_range(1, 0, 0)",
            "reverse_sort_range に渡せるのは",
        ),
        (
            "reverse_sort_range([1, 2], -1, 1)",
            "reverse_sort_range の開始位置は 0 以上",
        ),
        (
            "reverse_sort_range([1, 2], 2, 1)",
            "reverse_sort_range の開始位置は終了位置以下",
        ),
        (
            "reverse_sort_range([1, 2], 0, 3)",
            "reverse_sort_range の終了位置 3 は範囲外です",
        ),
        (
            'reverse_sort_range([1, "a"], 0, 2)',
            "reverse_sort_range できるのは",
        ),
    ],
)
def test_list_expansion12_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion12_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say first_third([1], [2]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say drop_smallest([1]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say indices_between([1], 1);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion12(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_third" in out
    assert "drop_smallest" in out
    assert "reverse_sort_range" in out
