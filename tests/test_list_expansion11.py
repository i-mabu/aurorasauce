"""Phase 135 リストの拡充 11 のテスト（#135）。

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


# 📌 前半と後半
def test_first_and_second_half(capsys):
    out = _run(
        "say first_half([1, 2, 3, 4, 5]);"
        "say second_half([1, 2, 3, 4, 5]);"
        "say first_half([1, 2, 3, 4]);"
        "say second_half([1, 2, 3, 4]);"
        "say first_half([7]);"
        "say second_half([7]);"
        "say first_half([]);"
        "say second_half([]);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 3]\n"
        "AURORA: [4, 5]\n"
        "AURORA: [1, 2]\n"
        "AURORA: [3, 4]\n"
        "AURORA: [7]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 偶数位置と奇数位置の要素
def test_even_and_odd_index_elements(capsys):
    out = _run(
        "say even_index_elements([10, 20, 30, 40, 50]);"
        "say odd_index_elements([10, 20, 30, 40, 50]);"
        "say even_index_elements([]);"
        "say odd_index_elements([7]);"
        'say odd_index_elements(["a", "b", "c"]);',
        capsys,
    )

    assert out == (
        "AURORA: [10, 30, 50]\n"
        "AURORA: [20, 40]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["b"]\n'
    )


# 📌 局所的な最大と最小
def test_local_maxima_and_minima(capsys):
    out = _run(
        "say local_maxima([1, 3, 2, 4, 4, 1, 5]);"
        "say local_minima([3, 1, 2, 0, 0, 4]);"
        "say local_maxima([1, 2, 3]);"
        "say local_minima([3, 2, 1]);"
        "say local_maxima([1, 2]);"
        "say local_minima([]);"
        'say local_maxima(["a", "c", "b"]);',
        capsys,
    )

    assert out == (
        "AURORA: [3]\n"
        "AURORA: [1]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["c"]\n'
    )


# 📌 最小・最大要素の取り除き
def test_remove_min_and_max_element(capsys):
    out = _run(
        "say remove_min_element([3, 1, 2, 1]);"
        "say remove_max_element([3, 5, 2, 5]);"
        "say remove_min_element([7]);"
        "say remove_max_element([1.5, 2, -1]);"
        'say remove_max_element(["a", "c", "b"]);',
        capsys,
    )

    assert out == (
        "AURORA: [3, 2, 1]\n"
        "AURORA: [3, 2, 5]\n"
        "AURORA: []\n"
        "AURORA: [1.5, -1]\n"
        'AURORA: ["a", "b"]\n'
    )


# 📌 範囲の並び替えと回転
def test_sort_and_rotate_range(capsys):
    out = _run(
        "say sort_range([9, 3, 1, 2, 8], 1, 4);"
        "say sort_range([3, 1, 2], 0, 3);"
        "say sort_range([3, 1, 2], 1, 1);"
        'say sort_range(["x", "c", "a", "y"], 1, 3);'
        "say rotate_range([1, 2, 3, 4, 5], 1, 4, 1);"
        "say rotate_range([1, 2, 3, 4, 5], 1, 4, -1);"
        "say rotate_range([1, 2, 3], 0, 3, 4);"
        "say rotate_range([1, 2, 3], 1, 1, 2);"
        "say rotate_range([], 0, 0, 1);",
        capsys,
    )

    assert out == (
        "AURORA: [9, 1, 2, 3, 8]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [3, 1, 2]\n"
        'AURORA: ["x", "a", "c", "y"]\n'
        "AURORA: [1, 3, 4, 2, 5]\n"
        "AURORA: [1, 4, 2, 3, 5]\n"
        "AURORA: [2, 3, 1]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: []\n"
    )


# 📌 隣り合う数値の比
def test_adjacent_ratios(capsys):
    out = _run(
        "say adjacent_ratios([2, 6, 3]);"
        "say adjacent_ratios([4, 2, -1]);"
        "say adjacent_ratios([7]);"
        "say adjacent_ratios([]);",
        capsys,
    )

    assert out == (
        "AURORA: [3.0, 0.5]\n"
        "AURORA: [0.5, -0.5]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 符号の変化の件数
def test_count_sign_changes(capsys):
    out = _run(
        "say count_sign_changes([1, -2, 3, 4]);"
        "say count_sign_changes([1, 0, -1, 0, 2]);"
        "say count_sign_changes([1, 2, 3]);"
        "say count_sign_changes([0, 0]);"
        "say count_sign_changes([]);",
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
    )


# 📌 範囲内の件数
def test_count_between(capsys):
    out = _run(
        "say count_between([1, 2, 3, 4], 2, 3);"
        "say count_between([1, 2, 3], 5, 9);"
        "say count_between([], 1, 9);"
        'say count_between(["a", "c", "e"], "b", "e");'
        'say count_between([], "a", "z");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
    )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [3, 1, 2];"
        "say first_half(items);"
        "say remove_min_element(items);"
        "say sort_range(items, 0, 3);"
        "say rotate_range(items, 0, 3, 1);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [3, 1]\n"
        "AURORA: [3, 2]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [3, 1, 2]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe first_half(items) { serve count(items); }"
        "say first_half([1, 2, 3]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("first_half(1)", "first_half に渡せるのは"),
        ("second_half(1)", "second_half に渡せるのは"),
        (
            "even_index_elements(1)",
            "even_index_elements に渡せるのは",
        ),
        (
            "odd_index_elements(1)",
            "odd_index_elements に渡せるのは",
        ),
        ("local_maxima(1)", "local_maxima に渡せるのは"),
        (
            'local_maxima([1, "a", 2])',
            "local_maxima できるのは",
        ),
        (
            "local_minima([true, false, true])",
            "local_minima できるのは",
        ),
        (
            "remove_min_element([])",
            "空のリストには remove_min_element",
        ),
        (
            "remove_max_element(1)",
            "remove_max_element に渡せるのは",
        ),
        (
            'remove_min_element([1, "a"])',
            "remove_min_element できるのは",
        ),
        ("sort_range(1, 0, 0)", "sort_range に渡せるのは"),
        (
            "sort_range([1, 2], -1, 1)",
            "sort_range の開始位置は 0 以上",
        ),
        (
            "sort_range([1, 2], 2, 1)",
            "sort_range の開始位置は終了位置以下",
        ),
        (
            "sort_range([1, 2], 0, 3)",
            "sort_range の終了位置 3 は範囲外です",
        ),
        (
            'sort_range([1, "a"], 0, 2)',
            "sort_range できるのは",
        ),
        ("rotate_range(1, 0, 0, 1)", "rotate_range に渡せるのは"),
        (
            "rotate_range([1, 2], 0, 3, 1)",
            "rotate_range の終了位置 3 は範囲外です",
        ),
        (
            "rotate_range([1, 2], 0, 2, 0.5)",
            "rotate_range のずらす数は整数",
        ),
        ("adjacent_ratios(1)", "adjacent_ratios に渡せるのは"),
        (
            'adjacent_ratios([1, "a"])',
            "adjacent_ratios できるのは数値だけ",
        ),
        (
            "adjacent_ratios([0, 1])",
            "adjacent_ratios では0 では割れません",
        ),
        (
            "count_sign_changes([1, true])",
            "count_sign_changes できるのは数値だけ",
        ),
        ("count_between(1, 1, 2)", "count_between に渡せるのは"),
        (
            'count_between([1, 2], "a", "z")',
            "count_between の下限と上限は",
        ),
        (
            "count_between([1, 2], 3, 2)",
            "count_between の下限は上限以下",
        ),
        (
            'count_between([1, "a"], 1, 2)',
            "count_between できるのは",
        ),
    ],
)
def test_list_expansion11_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion11_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say first_half([1], [2]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say rotate_range([1], 0, 1);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say count_between([1], 1);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion11(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_half" in out
    assert "local_maxima" in out
    assert "count_between" in out
