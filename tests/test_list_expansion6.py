"""Phase 80 リストの拡充 6 のテスト（#80）。

変換・抽出・集計まわりを、字句解析から評価まで通して確認する。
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


# 📌 末尾からの部分リスト
def test_suffixes(capsys):
    out = _run(
        'say suffixes(["a", "b", "c"]);'
        "say suffixes([1]);"
        "say suffixes([]);",
        capsys,
    )

    assert out == (
        'AURORA: [["a", "b", "c"], ["b", "c"], ["c"], []]\n'
        "AURORA: [[1], []]\n"
        "AURORA: [[]]\n"
    )


# 📌 末尾の取り出しと落とし
def test_take_last_and_drop_last(capsys):
    out = _run(
        "say take_last([1, 2, 3, 4], 2);"
        "say drop_last([1, 2, 3, 4], 2);"
        "say take_last([1, 2], 0);"
        "say drop_last([1, 2], 0);"
        "say take_last([1, 2], 5);"
        "say drop_last([1, 2], 5);"
        "say take_last([], 1);"
        "say drop_last([], 1);",
        capsys,
    )

    assert out == (
        "AURORA: [3, 4]\n"
        "AURORA: [1, 2]\n"
        "AURORA: []\n"
        "AURORA: [1, 2]\n"
        "AURORA: [1, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 値の手前とその場所からの抽出
def test_take_and_drop_until_value(capsys):
    out = _run(
        "say take_until_value([1, 2, 3, 2], 2);"
        "say drop_until_value([1, 2, 3, 2], 2);"
        "say take_until_value([2, 1], 2);"
        "say drop_until_value([1, 2], 9);"
        "say take_until_value([1, 2], 9);"
        "say take_until_value([], 1);"
        "say drop_until_value([], 1);"
        "say take_until_value([1, true, 2], true);"
        "say drop_until_value([1, 1.0, 2], 1);",
        capsys,
    )

    assert out == (
        "AURORA: [1]\n"
        "AURORA: [2, 3, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [1, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [1]\n"
        "AURORA: [1, 1.0, 2]\n"
    )


# 📌 リスト全体の繰り返し
def test_repeat_list(capsys):
    out = _run(
        "say repeat_list([1, 2], 3);"
        "say repeat_list([1, 2], 1);"
        "say repeat_list([1, 2], 0);"
        "say repeat_list([], 3);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 1, 2, 1, 2]\n"
        "AURORA: [1, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 範囲の置き換え
def test_replace_range(capsys):
    out = _run(
        "say replace_range([1, 2, 3, 4, 5], 1, 4, [9]);"
        "say replace_range([1, 2, 3], 0, 3, []);"
        "say replace_range([1, 3], 1, 1, [2]);"
        "say replace_range([1, 2], 2, 2, [3]);"
        "say replace_range([], 0, 0, [1]);"
        "say replace_range([1, 2, 3], 1, 2, [7, 8]);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 9, 5]\n"
        "AURORA: []\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [1]\n"
        "AURORA: [1, 7, 8, 3]\n"
    )


# 📌 種類数・最頻の値・最も少ない値
def test_count_distinct_mode_and_least_common(capsys):
    out = _run(
        "say count_distinct([1, 2, 1, 3, 2]);"
        "say count_distinct([]);"
        "say count_distinct([1, 1.0, true]);"
        "say count_distinct([[1], [1], [2]]);"
        'say mode_value(["b", "a", "b", "a", "b"]);'
        "say mode_value([2, 1, 2, 1]);"
        "say mode_value([7]);"
        'say least_common_value(["b", "a", "b", "c", "b"]);'
        "say least_common_value([2, 1, 2, 1]);"
        "say mode_value([[1], [2], [1]]);",
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: b\n"
        "AURORA: 2\n"
        "AURORA: 7\n"
        "AURORA: a\n"
        "AURORA: 2\n"
        "AURORA: [1]\n"
    )


# 📌 値が占める割合
def test_value_ratio(capsys):
    out = _run(
        "say value_ratio([1, 2, 1, 1], 1);"
        "say value_ratio([1, 2], 9);"
        "say value_ratio([1, 1], 1);"
        "say value_ratio([1, true], true);",
        capsys,
    )

    assert out == (
        "AURORA: 0.75\n"
        "AURORA: 0.0\n"
        "AURORA: 1.0\n"
        "AURORA: 0.5\n"
    )


# 📌 回文の判定と連続した部分の包含判定
def test_palindrome_and_contains_sublist(capsys):
    out = _run(
        "say is_palindrome_list([1, 2, 1]);"
        "say is_palindrome_list([1, 2, 2, 1]);"
        "say is_palindrome_list([1, 2, 3]);"
        "say is_palindrome_list([7]);"
        "say is_palindrome_list([]);"
        "say is_palindrome_list([1, true, 1.0]);"
        "say contains_sublist([1, 2, 3, 4], [2, 3]);"
        "say contains_sublist([1, 2, 3], [3, 2]);"
        "say contains_sublist([1, 2], []);"
        "say contains_sublist([], []);"
        "say contains_sublist([1], [1, 2]);"
        "say contains_sublist([1, 1, 2], [1, 2]);",
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [1, 2, 3];"
        "say take_last(items, 1);"
        "say drop_until_value(items, 2);"
        "say repeat_list(items, 2);"
        "say replace_range(items, 0, 1, [9]);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [3]\n"
        "AURORA: [2, 3]\n"
        "AURORA: [1, 2, 3, 1, 2, 3]\n"
        "AURORA: [9, 2, 3]\n"
        "AURORA: [1, 2, 3]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe count_distinct(items) { serve count(items); }"
        "say count_distinct([1, 1, 2]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("suffixes(1)", "suffixes に渡せるのは"),
        ("take_last(1, 1)", "take_last に渡せるのは"),
        ("take_last([1], -1)", "take_last の個数は 0 以上"),
        ("drop_last([1], 1.5)", "drop_last の個数は整数"),
        ("take_until_value(1, 1)", "take_until_value に渡せるのは"),
        ("drop_until_value(1, 1)", "drop_until_value に渡せるのは"),
        ("repeat_list(1, 2)", "repeat_list に渡せるのは"),
        ("repeat_list([1], -1)", "repeat_list の回数は 0 以上"),
        ("repeat_list([1, 2], 500001)", "repeat_list の結果は"),
        ("replace_range(1, 0, 1, [])", "replace_range に渡せるのは"),
        (
            "replace_range([1], -1, 1, [])",
            "replace_range の開始位置は 0 以上",
        ),
        (
            "replace_range([1, 2], 2, 1, [])",
            "開始位置は終了位置以下",
        ),
        (
            "replace_range([1], 0, 2, [])",
            "replace_range の終了位置 2 は範囲外",
        ),
        (
            "replace_range([1], 0, 1, 2)",
            "replace_range に渡せるのは",
        ),
        ("count_distinct(1)", "count_distinct に渡せるのは"),
        ("mode_value([])", "空のリストのmode_valueは"),
        ("mode_value(1)", "mode_value に渡せるのは"),
        (
            "least_common_value([])",
            "空のリストのleast_common_valueは",
        ),
        ("value_ratio([], 1)", "空のリストのvalue_ratioは"),
        ("value_ratio(1, 1)", "value_ratio に渡せるのは"),
        (
            "is_palindrome_list(1)",
            "is_palindrome_list に渡せるのは",
        ),
        ("contains_sublist(1, [])", "contains_sublist に渡せるのは"),
        ("contains_sublist([], 1)", "contains_sublist に渡せるのは"),
    ],
)
def test_list_expansion6_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion6_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say suffixes([1], [2]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say take_last([1]);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion6(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "suffixes" in out
    assert "replace_range" in out
    assert "contains_sublist" in out
