"""Phase 113 リストの拡充 9 のテスト（#113）。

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


# 📌 位置の並びでの抽出・取り除き・置き換え
def test_take_drop_replace_at_indices(capsys):
    out = _run(
        "say take_at_indices([10, 20, 30], [2, 0, 2]);"
        "say take_at_indices([10, 20], []);"
        "say take_at_indices([10, 20], [1.0]);"
        "say drop_at_indices([10, 20, 30], [0, 0, 2]);"
        "say drop_at_indices([10, 20], []);"
        "say replace_at_indices([10, 20, 30], [1, 1], 99);"
        "say replace_at_indices([10, 20], [], 99);",
        capsys,
    )

    assert out == (
        "AURORA: [30, 10, 30]\n"
        "AURORA: []\n"
        "AURORA: [20]\n"
        "AURORA: [20]\n"
        "AURORA: [10, 20]\n"
        "AURORA: [10, 99, 30]\n"
        "AURORA: [10, 20]\n"
    )


# 📌 要素の移動
def test_move_element(capsys):
    out = _run(
        "say move_element([1, 2, 3, 4], 0, 2);"
        "say move_element([1, 2, 3, 4], 3, 0);"
        "say move_element([1, 2, 3], 1, 1);"
        "say move_element([1], 0, 0);",
        capsys,
    )

    assert out == (
        "AURORA: [2, 3, 1, 4]\n"
        "AURORA: [4, 1, 2, 3]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [1]\n"
    )


# 📌 値の並びでの取り除きと残し
def test_remove_and_keep_values(capsys):
    out = _run(
        "say remove_values([1, 2, 1, 3, true], [1, 3]);"
        "say keep_values([1, 2, 1, 3, true], [1, 3]);"
        "say remove_values([1, 1.0, 2], [1]);"
        "say keep_values([[1], [2], [1]], [[1]]);"
        "say remove_values([1, 2], []);"
        "say keep_values([1, 2], []);"
        "say remove_values([], [1]);",
        capsys,
    )

    assert out == (
        "AURORA: [2, true]\n"
        "AURORA: [1, 1, 3]\n"
        "AURORA: [2]\n"
        "AURORA: [[1], [1]]\n"
        "AURORA: [1, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 連続の件数と最長・最短
def test_run_counts_and_lengths(capsys):
    out = _run(
        "say count_runs([1, 1, 2, 2, 2, 1]);"
        "say count_runs([]);"
        "say count_runs([7]);"
        "say count_runs([1, 1.0, true, true]);"
        "say longest_run_length([1, 1, 2, 2, 2, 1]);"
        "say shortest_run_length([1, 1, 2, 2, 2, 1]);"
        "say longest_run_length([7]);"
        "say shortest_run_length([[1], [1], [2]]);",
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: 3\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
    )


# 📌 最頻・最少の値
def test_most_and_least_common_values(capsys):
    out = _run(
        'say most_common_values(["a", "b", "a", "b", "c"]);'
        'say least_common_values(["a", "b", "a", "b", "c"]);'
        "say most_common_values([1, 1.0, true, 2]);"
        "say least_common_values([1, 1.0, true, 2]);"
        "say most_common_values([7]);"
        "say least_common_values([[1], [2], [1]]);",
        capsys,
    )

    assert out == (
        'AURORA: ["a", "b"]\n'
        'AURORA: ["c"]\n'
        "AURORA: [1]\n"
        "AURORA: [true, 2]\n"
        "AURORA: [7]\n"
        "AURORA: [[2]]\n"
    )


# 📌 長さの違うリストの対応付けと埋めた転置
def test_zip_longest_and_transpose_padded(capsys):
    out = _run(
        'say zip_longest_lists([1, 2, 3], ["a"], 0);'
        'say zip_longest_lists([1], ["a", "b"], 0);'
        "say zip_longest_lists([], [], 0);"
        "say zip_longest_lists([1, 2], [3, 4], 0);"
        "say transpose_padded([[1, 2], [3]], 0);"
        "say transpose_padded([[1], [2, 3]], 0);"
        "say transpose_padded([], 0);"
        "say transpose_padded([[], []], 0);"
        "say transpose_padded([[1, 2], [3, 4]], 0);",
        capsys,
    )

    assert out == (
        'AURORA: [[1, "a"], [2, 0], [3, 0]]\n'
        'AURORA: [[1, "a"], [0, "b"]]\n'
        "AURORA: []\n"
        "AURORA: [[1, 3], [2, 4]]\n"
        "AURORA: [[1, 3], [2, 0]]\n"
        "AURORA: [[1, 2], [0, 3]]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [[1, 3], [2, 4]]\n"
    )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [1, 2, 1, 3];"
        "say take_at_indices(items, [0, 2]);"
        "say drop_at_indices(items, [0]);"
        "say replace_at_indices(items, [0], 9);"
        "say move_element(items, 0, 3);"
        "say remove_values(items, [1]);"
        "say keep_values(items, [1]);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [1, 1]\n"
        "AURORA: [2, 1, 3]\n"
        "AURORA: [9, 2, 1, 3]\n"
        "AURORA: [2, 1, 3, 1]\n"
        "AURORA: [2, 3]\n"
        "AURORA: [1, 1]\n"
        "AURORA: [1, 2, 1, 3]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe count_runs(items) { serve count(items); }"
        "say count_runs([1, 1, 2]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("take_at_indices(1, [0])", "take_at_indices に渡せるのは"),
        ("take_at_indices([1], 0)", "take_at_indices に渡せるのは"),
        (
            "take_at_indices([1], [1])",
            "take_at_indices の位置 1 は範囲外です",
        ),
        (
            "take_at_indices([1], [-1])",
            "take_at_indices の位置 -1 は範囲外です",
        ),
        (
            "take_at_indices([1], [0.5])",
            "take_at_indices の位置は整数",
        ),
        (
            "take_at_indices([], [0])",
            "take_at_indices の位置 0 は範囲外です",
        ),
        ("drop_at_indices(1, [0])", "drop_at_indices に渡せるのは"),
        (
            "drop_at_indices([1], [2])",
            "drop_at_indices の位置 2 は範囲外です",
        ),
        (
            "replace_at_indices(1, [0], 9)",
            "replace_at_indices に渡せるのは",
        ),
        (
            "replace_at_indices([1], [2], 9)",
            "replace_at_indices の位置 2 は範囲外です",
        ),
        ("move_element(1, 0, 0)", "move_element に渡せるのは"),
        (
            "move_element([1], 1, 0)",
            "move_element の位置 1 は範囲外です",
        ),
        (
            "move_element([1], 0, 1)",
            "move_element の位置 1 は範囲外です",
        ),
        (
            "move_element([], 0, 0)",
            "空のリストには move_element",
        ),
        ("remove_values(1, [1])", "remove_values に渡せるのは"),
        ("remove_values([1], 1)", "remove_values に渡せるのは"),
        ("keep_values(1, [1])", "keep_values に渡せるのは"),
        ("keep_values([1], 1)", "keep_values に渡せるのは"),
        ("count_runs(1)", "count_runs に渡せるのは"),
        (
            "longest_run_length([])",
            "空のリストのlongest_run_lengthは",
        ),
        (
            "shortest_run_length([])",
            "空のリストのshortest_run_lengthは",
        ),
        (
            "most_common_values([])",
            "空のリストのmost_common_valuesは",
        ),
        (
            "least_common_values([])",
            "空のリストのleast_common_valuesは",
        ),
        (
            "zip_longest_lists(1, [], 0)",
            "zip_longest_lists に渡せるのは",
        ),
        (
            "zip_longest_lists([], 1, 0)",
            "zip_longest_lists に渡せるのは",
        ),
        ("transpose_padded(1, 0)", "transpose_padded に渡せるのは"),
        (
            "transpose_padded([[1], 2], 0)",
            "transpose_padded に渡せるのは",
        ),
    ],
)
def test_list_expansion9_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion9_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say count_runs([1], [2]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say move_element([1], 0);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion9(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "take_at_indices" in out
    assert "most_common_values" in out
    assert "transpose_padded" in out
