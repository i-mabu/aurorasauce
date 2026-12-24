"""Phase 102 リストの拡充 8 のテスト（#102）。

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


# 📌 最後の値の取り除きと最初・最後の値の置き換え
def test_remove_last_and_replace_first_last(capsys):
    out = _run(
        "say remove_last_value([1, 2, 1, 2], 2);"
        "say remove_last_value([2], 2);"
        "say replace_first_value([1, 2, 1, 2], 2, 9);"
        "say replace_last_value([1, 2, 1, 2], 2, 9);"
        "say replace_first_value([1, true], true, 9);"
        "say replace_last_value([1, 1.0], 1, 9);"
        "say remove_last_value([[1], [2], [1]], [1]);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 1]\n"
        "AURORA: []\n"
        "AURORA: [1, 9, 1, 2]\n"
        "AURORA: [1, 2, 1, 9]\n"
        "AURORA: [1, 9]\n"
        "AURORA: [1, 9]\n"
        "AURORA: [[1], [2]]\n"
    )


# 📌 先頭・末尾に続く値の取り除き
def test_trim_start_and_end_value(capsys):
    out = _run(
        "say trim_start_value([0, 0, 1, 0, 2], 0);"
        "say trim_end_value([1, 0, 2, 0, 0], 0);"
        "say trim_start_value([1, 2], 0);"
        "say trim_end_value([1, 2], 0);"
        "say trim_start_value([0, 0], 0);"
        "say trim_end_value([], 0);"
        "say trim_start_value([true, true, 1], true);"
        "say trim_end_value([2, 1.0, 1], 1);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 0, 2]\n"
        "AURORA: [1, 0, 2]\n"
        "AURORA: [1, 2]\n"
        "AURORA: [1, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [1]\n"
        "AURORA: [2]\n"
    )


# 📌 連続した同じ値の組分けと連続の長さ・値
def test_group_consecutive_and_runs(capsys):
    out = _run(
        'say group_consecutive(["a", "a", "b", "b", "b", "a"]);'
        'say run_lengths(["a", "a", "b", "b", "b", "a"]);'
        'say run_values(["a", "a", "b", "b", "b", "a"]);'
        "say group_consecutive([]);"
        "say run_lengths([]);"
        "say run_values([]);"
        "say group_consecutive([7]);"
        "say run_lengths([1, 1.0, true, true]);"
        "say run_values([1, 1.0, true, true]);"
        "say group_consecutive([[1], [1], [2]]);",
        capsys,
    )

    assert out == (
        'AURORA: [["a", "a"], ["b", "b", "b"], ["a"]]\n'
        "AURORA: [2, 3, 1]\n"
        'AURORA: ["a", "b", "a"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [[7]]\n"
        "AURORA: [2, 2]\n"
        "AURORA: [1, true]\n"
        "AURORA: [[[1], [1]], [[2]]]\n"
    )


# 📌 均等な切り分け
def test_split_into(capsys):
    out = _run(
        "say split_into([1, 2, 3, 4, 5], 2);"
        "say split_into([1, 2, 3, 4, 5, 6], 3);"
        "say split_into([1, 2, 3], 1);"
        "say split_into([1, 2], 4);"
        "say split_into([], 3);"
        "say split_into([1, 2, 3, 4], 2.0);",
        capsys,
    )

    assert out == (
        "AURORA: [[1, 2, 3], [4, 5]]\n"
        "AURORA: [[1, 2], [3, 4], [5, 6]]\n"
        "AURORA: [[1, 2, 3]]\n"
        "AURORA: [[1], [2], [], []]\n"
        "AURORA: [[], [], []]\n"
        "AURORA: [[1, 2], [3, 4]]\n"
    )


# 📌 間隔を空けた窓
def test_windows_with_step(capsys):
    out = _run(
        "say windows_with_step([1, 2, 3, 4, 5, 6], 2, 2);"
        "say windows_with_step([1, 2, 3, 4, 5], 3, 1);"
        "say windows_with_step([1, 2, 3, 4, 5], 2, 3);"
        "say windows_with_step([1, 2], 3, 1);"
        "say windows_with_step([], 1, 1);"
        "say windows_with_step([1, 2, 3], 3, 5);",
        capsys,
    )

    assert out == (
        "AURORA: [[1, 2], [3, 4], [5, 6]]\n"
        "AURORA: [[1, 2, 3], [2, 3, 4], [3, 4, 5]]\n"
        "AURORA: [[1, 2], [4, 5]]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [[1, 2, 3]]\n"
    )


# 📌 共通する種類の件数と包含・共通なしの判定
def test_count_common_subset_disjoint(capsys):
    out = _run(
        "say count_common([1, 2, 2, 3], [2, 3, 4]);"
        "say count_common([1, 2], [3, 4]);"
        "say count_common([], [1]);"
        "say count_common([1, 1.0, true], [1, true, true]);"
        "say count_common([[1], [2]], [[2], [3]]);"
        "say is_subset([2, 3, 3], [1, 2, 3, 4]);"
        "say is_subset([2, 5], [1, 2, 3]);"
        "say is_subset([], [1]);"
        "say is_subset([], []);"
        "say is_subset([1], []);"
        "say is_disjoint([1, 2], [3, 4]);"
        "say is_disjoint([1, 2], [2, 3]);"
        "say is_disjoint([], [1]);"
        "say is_disjoint([], []);",
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
    )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [0, 1, 2, 2, 0];"
        "say remove_last_value(items, 2);"
        "say replace_first_value(items, 2, 9);"
        "say trim_start_value(items, 0);"
        "say group_consecutive(items);"
        "say split_into(items, 2);"
        "say windows_with_step(items, 2, 2);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [0, 1, 2, 0]\n"
        "AURORA: [0, 1, 9, 2, 0]\n"
        "AURORA: [1, 2, 2, 0]\n"
        "AURORA: [[0], [1], [2, 2], [0]]\n"
        "AURORA: [[0, 1, 2], [2, 0]]\n"
        "AURORA: [[0, 1], [2, 2]]\n"
        "AURORA: [0, 1, 2, 2, 0]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe run_lengths(items) { serve count(items); }"
        "say run_lengths([1, 1, 2]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("remove_last_value(1, 1)", "remove_last_value に渡せるのは"),
        (
            "remove_last_value([1], 2)",
            "remove_last_value の値はリストにありません",
        ),
        ("remove_last_value([], 1)", "remove_last_value の値は"),
        (
            "replace_first_value(1, 1, 2)",
            "replace_first_value に渡せるのは",
        ),
        (
            "replace_first_value([1], 2, 9)",
            "replace_first_value の値はリストにありません",
        ),
        (
            "replace_last_value(1, 1, 2)",
            "replace_last_value に渡せるのは",
        ),
        (
            "replace_last_value([1], 2, 9)",
            "replace_last_value の値はリストにありません",
        ),
        ("trim_start_value(1, 0)", "trim_start_value に渡せるのは"),
        ("trim_end_value(1, 0)", "trim_end_value に渡せるのは"),
        ("group_consecutive(1)", "group_consecutive に渡せるのは"),
        ("run_lengths(1)", "run_lengths に渡せるのは"),
        ("run_values(1)", "run_values に渡せるのは"),
        ("split_into(1, 2)", "split_into に渡せるのは"),
        ("split_into([1], 0)", "split_into の個数は 1 から"),
        ("split_into([1], 10001)", "split_into の個数は 1 から"),
        ("split_into([1], 1.5)", "split_into の個数は整数"),
        (
            "windows_with_step(1, 1, 1)",
            "windows_with_step に渡せるのは",
        ),
        (
            "windows_with_step([1], 0, 1)",
            "windows_with_step の大きさは 1 以上",
        ),
        (
            "windows_with_step([1], 1, 0)",
            "windows_with_step の間隔は 1 以上",
        ),
        (
            "windows_with_step([1], 1.5, 1)",
            "windows_with_step の大きさは整数",
        ),
        (
            "windows_with_step([1], 1, 0.5)",
            "windows_with_step の間隔は整数",
        ),
        ("count_common(1, [])", "count_common に渡せるのは"),
        ("count_common([], 1)", "count_common に渡せるのは"),
        ("is_subset(1, [])", "is_subset に渡せるのは"),
        ("is_subset([], 1)", "is_subset に渡せるのは"),
        ("is_disjoint(1, [])", "is_disjoint に渡せるのは"),
        ("is_disjoint([], 1)", "is_disjoint に渡せるのは"),
    ],
)
def test_list_expansion8_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion8_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say run_lengths([1], [2]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say replace_first_value([1], 1);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion8(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "remove_last_value" in out
    assert "group_consecutive" in out
    assert "is_disjoint" in out
