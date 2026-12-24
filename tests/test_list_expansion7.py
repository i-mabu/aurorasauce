"""Phase 91 リストの拡充 7 のテスト（#91）。

検索・変換・集計まわりを、字句解析から評価まで通して確認する。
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


# 📌 連続した部分の最初・最後の位置と件数
def test_sublist_positions_and_count(capsys):
    out = _run(
        "say index_of_sublist([1, 2, 3, 2, 3], [2, 3]);"
        "say last_index_of_sublist([1, 2, 3, 2, 3], [2, 3]);"
        "say count_sublist([1, 1, 1], [1, 1]);"
        "say index_of_sublist([1, 2], [3]);"
        "say last_index_of_sublist([1, 2], [3]);"
        "say count_sublist([1, 2], [3]);"
        "say index_of_sublist([1, 2], []);"
        "say last_index_of_sublist([1, 2], []);"
        "say count_sublist([1, 2], []);"
        "say index_of_sublist([], []);"
        "say last_index_of_sublist([], []);"
        "say count_sublist([], []);"
        "say index_of_sublist([], [1]);"
        "say count_sublist([1], [1, 2]);"
        "say index_of_sublist([1, true, 2], [true]);"
        "say index_of_sublist([1, 1.0, 2], [1]);"
        "say count_sublist([[1], [1], [1]], [[1]]);",
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: 3\n"
        "AURORA: 2\n"
        "AURORA: -1\n"
        "AURORA: -1\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: -1\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 3\n"
    )


# 📌 連続した部分の置換と取り除き
def test_replace_and_remove_sublist(capsys):
    out = _run(
        "say replace_sublist([1, 2, 3, 2, 3], [2, 3], [9]);"
        "say remove_sublist([1, 2, 3, 2, 3], [2, 3]);"
        "say replace_sublist([1, 1, 1], [1, 1], [9]);"
        "say remove_sublist([1, 1, 1], [1, 1]);"
        "say replace_sublist([1, 2], [3], [9]);"
        "say remove_sublist([], [1]);"
        "say replace_sublist([1, 2], [1, 2], []);"
        "say replace_sublist([1, 2], [1], [7, 8]);"
        "say replace_sublist([1, true], [true], [9]);"
        "say remove_sublist([1, 1.0], [1]);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 9, 9]\n"
        "AURORA: [1]\n"
        "AURORA: [9, 1]\n"
        "AURORA: [1]\n"
        "AURORA: [1, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [7, 8, 2]\n"
        "AURORA: [1, 9]\n"
        "AURORA: []\n"
    )


# 📌 重複する値・1 回だけの値・指定の個数の値
def test_duplicate_singleton_and_count_values(capsys):
    out = _run(
        'say duplicate_values(["b", "a", "b", "c", "a"]);'
        'say singleton_values(["b", "a", "b", "c", "a"]);'
        'say values_with_count(["b", "a", "b", "c", "a"], 2);'
        'say values_with_count(["b", "a", "b"], 1);'
        'say values_with_count(["b", "a", "b"], 3);'
        "say duplicate_values([]);"
        "say singleton_values([]);"
        "say duplicate_values([1, 1.0, true, true]);"
        "say singleton_values([1, 1.0, 2]);"
        "say duplicate_values([[1], [2], [1]]);",
        capsys,
    )

    assert out == (
        'AURORA: ["b", "a"]\n'
        'AURORA: ["c"]\n'
        'AURORA: ["b", "a"]\n'
        'AURORA: ["a"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [1, true]\n"
        "AURORA: [2]\n"
        "AURORA: [[1]]\n"
    )


# 📌 重複の判定
def test_has_duplicates_and_all_distinct(capsys):
    out = _run(
        "say has_duplicates([1, 2, 1]);"
        "say has_duplicates([1, 2, 3]);"
        "say has_duplicates([]);"
        "say has_duplicates([7]);"
        "say all_distinct([1, 2, 3]);"
        "say all_distinct([1, 2, 1]);"
        "say all_distinct([]);"
        "say all_distinct([1, true]);"
        "say all_distinct([1, 1.0]);",
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 隣り合う組
def test_adjacent_pairs(capsys):
    out = _run(
        "say adjacent_pairs([1, 2, 3]);"
        "say adjacent_pairs([1, 2]);"
        "say adjacent_pairs([1]);"
        "say adjacent_pairs([]);"
        'say adjacent_pairs(["a", "b", "c", "d"]);',
        capsys,
    )

    assert out == (
        "AURORA: [[1, 2], [2, 3]]\n"
        "AURORA: [[1, 2]]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: [["a", "b"], ["b", "c"], ["c", "d"]]\n'
    )


# 📌 連続の展開
def test_expand_runs(capsys):
    out = _run(
        'say expand_runs([["a", 2], ["b", 1], ["c", 0]]);'
        "say expand_runs([]);"
        "say expand_runs([[1, 3]]);"
        "say expand_runs([[[1], 2]]);"
        "say expand_runs([[1, 2.0]]);",
        capsys,
    )

    assert out == (
        'AURORA: ["a", "a", "b"]\n'
        "AURORA: []\n"
        "AURORA: [1, 1, 1]\n"
        "AURORA: [[1], [1]]\n"
        "AURORA: [1, 1]\n"
    )


# 📌 末尾からの取り出し
def test_nth_from_end(capsys):
    out = _run(
        "say nth_from_end([10, 20, 30], 0);"
        "say nth_from_end([10, 20, 30], 1);"
        "say nth_from_end([10, 20, 30], 2);"
        "say nth_from_end([7], 0);"
        "say nth_from_end([10, 20], 1.0);",
        capsys,
    )

    assert out == (
        "AURORA: 30\n"
        "AURORA: 20\n"
        "AURORA: 10\n"
        "AURORA: 7\n"
        "AURORA: 10\n"
    )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [1, 2, 3, 2, 3];"
        "say replace_sublist(items, [2, 3], [9]);"
        "say remove_sublist(items, [2, 3]);"
        "say duplicate_values(items);"
        "say adjacent_pairs(items);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [1, 9, 9]\n"
        "AURORA: [1]\n"
        "AURORA: [2, 3]\n"
        "AURORA: [[1, 2], [2, 3], [3, 2], [2, 3]]\n"
        "AURORA: [1, 2, 3, 2, 3]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe duplicate_values(items) { serve count(items); }"
        "say duplicate_values([1, 1, 2]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("index_of_sublist(1, [])", "index_of_sublist に渡せるのは"),
        ("index_of_sublist([], 1)", "index_of_sublist に渡せるのは"),
        (
            "last_index_of_sublist(1, [])",
            "last_index_of_sublist に渡せるのは",
        ),
        ("count_sublist([], 1)", "count_sublist に渡せるのは"),
        ("replace_sublist(1, [1], [])", "replace_sublist に渡せるのは"),
        ("replace_sublist([1], 1, [])", "replace_sublist に渡せるのは"),
        ("replace_sublist([1], [1], 2)", "replace_sublist に渡せるのは"),
        (
            "replace_sublist([1], [], [2])",
            "replace_sublist の探す並びは空にできません",
        ),
        ("remove_sublist([1], [])", "remove_sublist の探す並びは"),
        ("remove_sublist(1, [1])", "remove_sublist に渡せるのは"),
        ("duplicate_values(1)", "duplicate_values に渡せるのは"),
        ("singleton_values(1)", "singleton_values に渡せるのは"),
        ("values_with_count(1, 1)", "values_with_count に渡せるのは"),
        (
            "values_with_count([1], 0)",
            "values_with_count の個数は 1 以上",
        ),
        ("values_with_count([1], 1.5)", "values_with_count の個数は整数"),
        ("has_duplicates(1)", "has_duplicates に渡せるのは"),
        ("all_distinct(1)", "all_distinct に渡せるのは"),
        ("adjacent_pairs(1)", "adjacent_pairs に渡せるのは"),
        ("expand_runs(1)", "expand_runs に渡せるのは"),
        ("expand_runs([1])", "expand_runs の要素は"),
        ("expand_runs([[1]])", "expand_runs の要素は"),
        ("expand_runs([[1, 2, 3]])", "expand_runs の要素は"),
        ("expand_runs([[1, -1]])", "expand_runs の個数は 0 以上"),
        ("expand_runs([[1, 1.5]])", "expand_runs の個数は整数"),
        (
            "expand_runs([[1, 1000001]])",
            "expand_runs の結果は",
        ),
        ("nth_from_end(1, 0)", "nth_from_end に渡せるのは"),
        ("nth_from_end([1], -1)", "nth_from_end の位置は 0 以上"),
        ("nth_from_end([1], 1)", "nth_from_end の位置 1 は範囲外"),
        ("nth_from_end([], 0)", "nth_from_end の位置 0 は範囲外"),
        ("nth_from_end([1], 0.5)", "nth_from_end の位置は整数"),
    ],
)
def test_list_expansion7_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion7_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say duplicate_values([1], [2]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say replace_sublist([1], [1]);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion7(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "index_of_sublist" in out
    assert "duplicate_values" in out
    assert "nth_from_end" in out
