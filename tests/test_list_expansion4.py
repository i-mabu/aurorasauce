"""Phase 58 リストの拡充 4 のテスト（#58）。

変換・分割・検索まわりを、字句解析から評価まで通して確認する。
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


# 📌 隣り合う重複の圧縮と連続の数え上げ
def test_dedupe_adjacent_and_runs_of(capsys):
    out = _run(
        "say dedupe_adjacent([1, 1, 2, 1, 1]);"
        "say dedupe_adjacent([]);"
        "say dedupe_adjacent([1, 1.0, true, true]);"
        "say runs_of([1, 1, 2, 1]);"
        "say runs_of([]);"
        'say runs_of(["a"]);',
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 1]\n"
        "AURORA: []\n"
        "AURORA: [1, true]\n"
        "AURORA: [[1, 2], [2, 1], [1, 1]]\n"
        "AURORA: []\n"
        'AURORA: [["a", 1]]\n'
    )


# 📌 値での分割
def test_split_by_value(capsys):
    out = _run(
        'say split_by_value([1, 0, 2, 0, 3], 0);'
        'say split_by_value([0, 1, 0], 0);'
        'say split_by_value([1, 0, 0, 2], 0);'
        'say split_by_value([], 0);'
        'say split_by_value([1, 2], 9);',
        capsys,
    )

    assert out == (
        "AURORA: [[1], [2], [3]]\n"
        "AURORA: [[], [1], []]\n"
        "AURORA: [[1], [], [2]]\n"
        "AURORA: [[]]\n"
        "AURORA: [[1, 2]]\n"
    )


# 📌 位置の検索
def test_indices_of(capsys):
    out = _run(
        'say indices_of(["a", "b", "a"], "a");'
        'say indices_of([1, 2], 9);'
        "say indices_of([1, 1.0, true], 1);"
        "say indices_of([], 1);",
        capsys,
    )

    assert out == (
        "AURORA: [0, 2]\n"
        "AURORA: []\n"
        "AURORA: [0, 1]\n"
        "AURORA: []\n"
    )


# 📌 先頭・末尾の一致
def test_starts_and_ends_with_list(capsys):
    out = _run(
        "say starts_with_list([1, 2, 3], [1, 2]);"
        "say starts_with_list([1, 2], [1, 2, 3]);"
        "say starts_with_list([1], []);"
        "say ends_with_list([1, 2, 3], [2, 3]);"
        "say ends_with_list([1, 2], [3]);"
        "say ends_with_list([], []);",
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


# 📌 共通する先頭・末尾
def test_common_prefix_and_suffix(capsys):
    out = _run(
        "say common_prefix([[1, 2, 3], [1, 2, 4], [1, 5]]);"
        "say common_prefix([[1], [2]]);"
        "say common_prefix([]);"
        "say common_prefix([[1, 2]]);"
        "say common_suffix([[1, 2, 3], [4, 2, 3]]);"
        "say common_suffix([[1], [2]]);"
        "say common_suffix([]);",
        capsys,
    )

    assert out == (
        "AURORA: [1]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [1, 2]\n"
        "AURORA: [2, 3]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 位置の要素の移動
def test_move_to_front_and_back(capsys):
    out = _run(
        'say move_to_front(["a", "b", "c"], 2);'
        'say move_to_front(["a", "b"], 0);'
        'say move_to_back(["a", "b", "c"], 0);'
        'say move_to_back(["a"], 0);',
        capsys,
    )

    assert out == (
        'AURORA: ["c", "a", "b"]\n'
        'AURORA: ["a", "b"]\n'
        'AURORA: ["b", "c", "a"]\n'
        'AURORA: ["a"]\n'
    )


# 📌 並びの確認と並んだリストへの挿入
def test_is_sorted_list_and_insert_sorted(capsys):
    out = _run(
        "say is_sorted_list([1, 2, 2, 3]);"
        "say is_sorted_list([1, 3, 2]);"
        'say is_sorted_list([3, 2, 2, 1], "desc");'
        'say is_sorted_list(["a", "b"]);'
        "say is_sorted_list([]);"
        "say insert_sorted([1, 3, 5], 4);"
        "say insert_sorted([1, 3, 3], 3);"
        "say insert_sorted([], 2);"
        'say insert_sorted(["a", "c"], "b");'
        "say insert_sorted([2, 3], 1);"
        "say insert_sorted([1, 2], 3);",
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: [1, 3, 4, 5]\n"
        "AURORA: [1, 3, 3, 3]\n"
        "AURORA: [2]\n"
        'AURORA: ["a", "b", "c"]\n'
        "AURORA: [1, 2, 3]\n"
        "AURORA: [1, 2, 3]\n"
    )


# 📌 2 個ずつの組分け
def test_pair_up(capsys):
    out = _run(
        "say pair_up([1, 2, 3, 4]);"
        "say pair_up([1, 2, 3]);"
        "say pair_up([]);",
        capsys,
    )

    assert out == (
        "AURORA: [[1, 2], [3, 4]]\n"
        "AURORA: [[1, 2], [3]]\n"
        "AURORA: []\n"
    )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [3, 1, 2];"
        "say move_to_front(items, 1);"
        "say dedupe_adjacent(items);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [1, 3, 2]\n"
        "AURORA: [3, 1, 2]\n"
        "AURORA: [3, 1, 2]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe pair_up(items) { serve count(items); }"
        "say pair_up([1, 2, 3]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('dedupe_adjacent("abc")', "dedupe_adjacent に渡せるのは"),
        ("runs_of(1)", "runs_of に渡せるのは"),
        ("split_by_value(1, 0)", "split_by_value に渡せるのは"),
        ("indices_of(1, 0)", "indices_of に渡せるのは"),
        ("starts_with_list([1], 1)", "starts_with_list に渡せるのは"),
        ("ends_with_list(1, [1])", "ends_with_list に渡せるのは"),
        ("common_prefix([1])", "common_prefix の 1 番目は"),
        ("common_suffix([[1], 2])", "common_suffix の 2 番目は"),
        ("move_to_front([1], 1)", "move_to_front の位置 1 は範囲外"),
        ("move_to_back([], 0)", "空のリストには move_to_back"),
        ("move_to_front([1], -1)", "move_to_front の位置 -1 は範囲外"),
        ('is_sorted_list([1], "up")', "is_sorted_list の向きは"),
        ("is_sorted_list([1, \"a\"])", "is_sorted_list できるのは"),
        ("is_sorted_list([true])", "is_sorted_list できるのは"),
        ("insert_sorted([3, 1], 2)", "小さい順に並んだリストだけ"),
        ('insert_sorted([1], "a")', "insert_sorted できるのは"),
        ("insert_sorted([1], true)", "insert_sorted の値は"),
        ("pair_up(1)", "pair_up に渡せるのは"),
    ],
)
def test_list_expansion4_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion4_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say pair_up([1], [2]);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion4(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "dedupe_adjacent" in out
    assert "insert_sorted" in out
    assert "pair_up" in out
