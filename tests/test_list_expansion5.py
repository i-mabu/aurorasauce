"""Phase 69 リストの拡充 5 のテスト（#69）。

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


# 📌 先頭の同じ値の取り出しと落とし
def test_take_and_drop_while_value(capsys):
    out = _run(
        "say take_while_value([1, 1, 2, 1], 1);"
        "say drop_while_value([1, 1, 2, 1], 1);"
        "say take_while_value([2, 1], 1);"
        "say drop_while_value([1, 1], 1);"
        "say take_while_value([], 1);"
        "say drop_while_value([], 1);"
        "say take_while_value([1, 1.0, true], 1);"
        "say drop_while_value([true, true, 1], true);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 1]\n"
        "AURORA: [2, 1]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [1, 1.0]\n"
        "AURORA: [1]\n"
    )


# 📌 間隔を空けた抽出
def test_every_nth(capsys):
    out = _run(
        "say every_nth([10, 20, 30, 40, 50], 2);"
        "say every_nth([10, 20, 30, 40, 50], 2, 1);"
        "say every_nth([10, 20], 1);"
        "say every_nth([10, 20], 5);"
        "say every_nth([10, 20], 2, 2);"
        "say every_nth([], 2);",
        capsys,
    )

    assert out == (
        "AURORA: [10, 30, 50]\n"
        "AURORA: [20, 40]\n"
        "AURORA: [10, 20]\n"
        "AURORA: [10]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 前後への埋め
def test_pad_lists(capsys):
    out = _run(
        "say pad_start_list([3, 4], 4, 0);"
        "say pad_end_list([3, 4], 4, 0);"
        "say pad_start_list([3, 4], 2, 0);"
        "say pad_end_list([3, 4], 1, 0);"
        "say pad_end_list([], 2, \"卵\");"
        "say pad_start_list([], 0, 0);",
        capsys,
    )

    assert out == (
        "AURORA: [0, 0, 3, 4]\n"
        "AURORA: [3, 4, 0, 0]\n"
        "AURORA: [3, 4]\n"
        "AURORA: [3, 4]\n"
        'AURORA: ["卵", "卵"]\n'
        "AURORA: []\n"
    )


# 📌 範囲の削除とリストの挿入
def test_remove_range_and_insert_list_at(capsys):
    out = _run(
        "say remove_range([1, 2, 3, 4, 5], 1, 4);"
        "say remove_range([1, 2, 3], 0, 3);"
        "say remove_range([1, 2, 3], 1, 1);"
        "say insert_list_at([1, 4], 1, [2, 3]);"
        "say insert_list_at([1], 0, [0]);"
        "say insert_list_at([1], 1, [2]);"
        "say insert_list_at([], 0, [1]);"
        "say insert_list_at([1], 1, []);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 5]\n"
        "AURORA: []\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [1, 2, 3, 4]\n"
        "AURORA: [0, 1]\n"
        "AURORA: [1, 2]\n"
        "AURORA: [1]\n"
        "AURORA: [1]\n"
    )


# 📌 最小・最大の位置
def test_arg_min_and_arg_max(capsys):
    out = _run(
        "say arg_min([30, 10, 20, 10]);"
        "say arg_max([30, 10, 20, 30]);"
        "say arg_min([5]);"
        'say arg_min(["b", "a", "c"]);'
        'say arg_max(["b", "a", "c"]);'
        "say arg_min([1.5, 1, 2]);",
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
    )


# 📌 最長の連続と全部同じかの判定
def test_longest_run_and_all_equal(capsys):
    out = _run(
        "say longest_run([1, 1, 2, 2, 2, 1]);"
        "say longest_run([1, 1, 2, 2]);"
        "say longest_run([7]);"
        "say longest_run([1, 1.0, true, true]);"
        "say all_equal([1, 1.0, 1]);"
        "say all_equal([1, true]);"
        "say all_equal([7]);"
        "say all_equal([]);",
        capsys,
    )

    assert out == (
        "AURORA: [2, 3]\n"
        "AURORA: [1, 2]\n"
        "AURORA: [7, 1]\n"
        "AURORA: [1, 2]\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
    )


# 📌 先頭からの部分リスト
def test_prefixes(capsys):
    out = _run(
        'say prefixes(["a", "b", "c"]);'
        "say prefixes([1]);"
        "say prefixes([]);",
        capsys,
    )

    assert out == (
        'AURORA: [[], ["a"], ["a", "b"], ["a", "b", "c"]]\n'
        "AURORA: [[], [1]]\n"
        "AURORA: [[]]\n"
    )


# 📌 深い平ら化
def test_flatten_deep(capsys):
    out = _run(
        "say flatten_deep([1, [2, [3, 4]], 5]);"
        "say flatten_deep([]);"
        "say flatten_deep([[], [[]]]);"
        'say flatten_deep([{"卵": 2}, ["牛乳"]]);'
        "add shared = [2];"
        "say flatten_deep([shared, shared]);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 3, 4, 5]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: [{"卵": 2}, "牛乳"]\n'
        "AURORA: [2, 2]\n"
    )


# 📌 自分自身を含むリストの深い平ら化は知らせる
def test_flatten_deep_rejects_self_reference(capsys):
    with pytest.raises(RuntimeError, match="自分自身を含まない"):
        _run(
            "add items = [1];"
            "push(items, items);"
            "say flatten_deep(items);",
            capsys,
        )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [1, 1, 2];"
        "say drop_while_value(items, 1);"
        "say pad_end_list(items, 5, 0);"
        "say remove_range(items, 0, 1);"
        "say insert_list_at(items, 1, [9]);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [2]\n"
        "AURORA: [1, 1, 2, 0, 0]\n"
        "AURORA: [1, 2]\n"
        "AURORA: [1, 9, 1, 2]\n"
        "AURORA: [1, 1, 2]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe arg_min(items) { serve count(items); }"
        "say arg_min([1, 2, 3]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('take_while_value("abc", 1)', "take_while_value に渡せるのは"),
        ("drop_while_value(1, 1)", "drop_while_value に渡せるのは"),
        ("every_nth(1, 2)", "every_nth に渡せるのは"),
        ("every_nth([1], 0)", "every_nth の間隔は 1 以上"),
        ("every_nth([1], -1)", "every_nth の間隔は 1 以上"),
        ("every_nth([1], 1.5)", "every_nth の間隔は整数"),
        ("every_nth([1], 1, -1)", "every_nth の開始位置は 0 以上"),
        ("pad_start_list(1, 2, 0)", "pad_start_list に渡せるのは"),
        ("pad_end_list([1], -1, 0)", "pad_end_list の長さは 0 以上"),
        ("pad_end_list([1], 1000001, 0)", "pad_end_list の結果は"),
        ("remove_range(1, 0, 1)", "remove_range に渡せるのは"),
        ("remove_range([1], -1, 1)", "remove_range の開始位置は 0 以上"),
        ("remove_range([1, 2], 2, 1)", "開始位置は終了位置以下"),
        ("remove_range([1], 0, 2)", "remove_range の終了位置 2 は範囲外"),
        ("insert_list_at(1, 0, [])", "insert_list_at に渡せるのは"),
        ("insert_list_at([1], 2, [])", "insert_list_at の位置 2 は範囲外"),
        ("insert_list_at([1], 0, 2)", "insert_list_at に渡せるのは"),
        ("arg_min([])", "空のリストのarg_minは"),
        ("arg_max([])", "空のリストのarg_maxは"),
        ('arg_min([1, "a"])', "arg_min できるのは"),
        ("arg_max([true])", "arg_max できるのは"),
        ("longest_run([])", "空のリストのlongest_runは"),
        ("longest_run(1)", "longest_run に渡せるのは"),
        ("all_equal(1)", "all_equal に渡せるのは"),
        ("prefixes(1)", "prefixes に渡せるのは"),
        ("flatten_deep(1)", "flatten_deep に渡せるのは"),
    ],
)
def test_list_expansion5_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion5_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say prefixes([1], [2]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say every_nth([1]);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion5(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "take_while_value" in out
    assert "insert_list_at" in out
    assert "flatten_deep" in out
