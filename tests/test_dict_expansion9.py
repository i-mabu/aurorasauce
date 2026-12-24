"""Phase 114 辞書の拡充 9 のテスト（#114）。

抽出・変換・集計まわりを、字句解析から評価まで通して確認する。
"""

import pytest

from asl.cli import run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 範囲・位置・大きさでの抽出
def test_slice_split_chunk_entries(capsys):
    out = _run(
        'say slice_entries({"a": 1, "b": 2, "c": 3}, 1, 3);'
        'say slice_entries({"a": 1, "b": 2}, 0, 0);'
        'say slice_entries({"a": 1, "b": 2}, 2, 2);'
        'say slice_entries({}, 0, 0);'
        'say split_entries({"a": 1, "b": 2, "c": 3}, 1);'
        'say split_entries({"a": 1}, 0);'
        'say split_entries({"a": 1}, 1);'
        "say split_entries({}, 0);"
        'say chunk_entries({"a": 1, "b": 2, "c": 3}, 2);'
        'say chunk_entries({"a": 1, "b": 2}, 5);'
        "say chunk_entries({}, 2);"
        'add stock = {"a": 1, "b": 2, "c": 3};'
        "say slice_entries(stock, 0, 1);"
        "say split_entries(stock, 2);"
        "say chunk_entries(stock, 2);"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"b": 2, "c": 3}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        "AURORA: {}\n"
        'AURORA: [{"a": 1}, {"b": 2, "c": 3}]\n'
        'AURORA: [{}, {"a": 1}]\n'
        'AURORA: [{"a": 1}, {}]\n'
        "AURORA: [{}, {}]\n"
        'AURORA: [{"a": 1, "b": 2}, {"c": 3}]\n'
        'AURORA: [{"a": 1, "b": 2}]\n'
        "AURORA: []\n"
        'AURORA: {"a": 1}\n'
        'AURORA: [{"a": 1, "b": 2}, {"c": 3}]\n'
        'AURORA: [{"a": 1, "b": 2}, {"c": 3}]\n'
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
    )


# 📌 しきい値でのキー検索
def test_keys_above_below_value(capsys):
    out = _run(
        'say keys_above_value({"a": 1, "b": 5, "c": 3}, 3);'
        'say keys_below_value({"a": 1, "b": 5, "c": 3}, 3);'
        'say keys_above_value({"a": 1.5, "b": -2}, 0);'
        'say keys_below_value({"a": 1.5, "b": -2}, 0);'
        "say keys_above_value({}, 0);"
        "say keys_below_value({}, 0);",
        capsys,
    )

    assert out == (
        'AURORA: ["b"]\n'
        'AURORA: ["a"]\n'
        'AURORA: ["a"]\n'
        'AURORA: ["b"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 空の値の取り除き、不足キーの補充、型ごとのキー集め
def test_remove_empty_fill_missing_group_by_type(capsys):
    out = _run(
        "say remove_empty_values("
        '{"a": "", "b": 0, "c": [], "d": false, "e": {},'
        ' "f": "x", "g": [0]});'
        "say remove_empty_values({});"
        'say fill_missing_keys({"a": 1}, ["b", "a", "c", "b"], 0);'
        'say fill_missing_keys({"a": 1}, [], 0);'
        'say fill_missing_keys({}, ["a"], [1]);'
        "say group_keys_by_type("
        '{"a": 1, "b": "x", "c": 2, "d": true, "e": [1],'
        ' "f": {"g": 1}});'
        "say group_keys_by_type({});"
        'add stock = {"a": "", "b": 1};'
        "say remove_empty_values(stock);"
        'say fill_missing_keys(stock, ["c"], 0);'
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"b": 0, "d": false, "f": "x", "g": [0]}\n'
        "AURORA: {}\n"
        'AURORA: {"a": 1, "b": 0, "c": 0}\n'
        'AURORA: {"a": 1}\n'
        'AURORA: {"a": [1]}\n'
        'AURORA: {"数値": ["a", "c"], "文字列": ["b"], '
        '"真偽値": ["d"], "リスト": ["e"], "辞書": ["f"]}\n'
        "AURORA: {}\n"
        'AURORA: {"b": 1}\n'
        'AURORA: {"a": "", "b": 1, "c": 0}\n'
        'AURORA: {"a": "", "b": 1}\n'
    )


# 📌 数値への加算
def test_increment_values(capsys):
    out = _run(
        'say increment_values({"a": 1, "b": 2.5}, 10);'
        'say increment_values({"a": 1, "b": 2}, -1);'
        "say increment_values({}, 10);"
        'add stock = {"a": 1};'
        "say increment_values(stock, 1);"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"a": 11, "b": 12.5}\n'
        'AURORA: {"a": 0, "b": 1}\n'
        "AURORA: {}\n"
        'AURORA: {"a": 2}\n'
        'AURORA: {"a": 1}\n'
    )


# 📌 値の長さの集計
def test_value_length_aggregates(capsys):
    out = _run(
        'say value_length_counts({"a": "xy", "b": [1], "c": "z"});'
        "say value_length_counts({});"
        'say total_value_length({"a": "xy", "b": [1], "c": {}});'
        "say total_value_length({});"
        'say longest_value_key({"a": "xy", "b": [1, 2, 3],'
        ' "c": "zz"});'
        'say shortest_value_key({"a": "xy", "b": [1], "c": "z"});'
        'say longest_value_key({"a": ""});'
        'say shortest_value_key({"a": ""});',
        capsys,
    )

    assert out == (
        'AURORA: {"1": 2, "2": 1}\n'
        "AURORA: {}\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: b\n"
        "AURORA: b\n"
        "AURORA: a\n"
        "AURORA: a\n"
    )


# 📌 同名のレシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        'recipe total_value_length(dict) { serve "自前"; }'
        'say total_value_length({"a": "xy"});',
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 範囲外の指定や形の違う入力は行番号付きエラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("slice_entries(1, 0, 1)", "slice_entries に渡せるのは"),
        (
            'slice_entries({"a": 1}, "0", 1)',
            "slice_entries の開始位置は数値",
        ),
        (
            'slice_entries({"a": 1}, 0, 1.5)',
            "slice_entries の終了位置は整数",
        ),
        (
            'slice_entries({"a": 1}, -1, 1)',
            "slice_entries の開始位置は 0 以上",
        ),
        (
            'slice_entries({"a": 1, "b": 2}, 2, 1)',
            "slice_entries の開始位置は終了位置以下",
        ),
        (
            'slice_entries({"a": 1}, 0, 2)',
            "slice_entries の終了位置 2 は範囲外です",
        ),
        ("split_entries(1, 0)", "split_entries に渡せるのは"),
        (
            'split_entries({"a": 1}, 1.5)',
            "split_entries の位置は整数",
        ),
        (
            'split_entries({"a": 1}, -1)',
            "split_entries の位置 -1 は範囲外です",
        ),
        (
            'split_entries({"a": 1}, 2)',
            "split_entries の位置 2 は範囲外です",
        ),
        ("chunk_entries(1, 2)", "chunk_entries に渡せるのは"),
        (
            'chunk_entries({"a": 1}, 0)',
            "chunk_entries の大きさは 1 以上",
        ),
        (
            'chunk_entries({"a": 1}, 1.5)',
            "chunk_entries の大きさは整数",
        ),
        ("keys_above_value(1, 0)", "keys_above_value に渡せるのは"),
        (
            'keys_above_value({"a": 1}, "0")',
            "keys_above_value のしきい値は有限の数値",
        ),
        (
            'keys_above_value({"a": 1}, true)',
            "keys_above_value のしきい値は有限の数値",
        ),
        (
            'keys_above_value({"a": "x"}, 0)',
            "keys_above_value のキー 'a' の値は有限の数値",
        ),
        (
            'keys_below_value({"a": true}, 0)',
            "keys_below_value のキー 'a' の値は有限の数値",
        ),
        (
            'keys_below_value({"a": 1}, "0")',
            "keys_below_value のしきい値は有限の数値",
        ),
        ("remove_empty_values(1)", "remove_empty_values に渡せるのは"),
        ("fill_missing_keys(1, [], 0)", "fill_missing_keys に渡せるのは"),
        (
            'fill_missing_keys({}, "a", 0)',
            "fill_missing_keys のキーは文字列のリスト",
        ),
        (
            "fill_missing_keys({}, [1], 0)",
            "fill_missing_keys のキーの 1 番目は文字列",
        ),
        ("group_keys_by_type(1)", "group_keys_by_type に渡せるのは"),
        ("increment_values(1, 1)", "increment_values に渡せるのは"),
        (
            'increment_values({"a": 1}, "1")',
            "increment_values の足す数は有限の数値",
        ),
        (
            'increment_values({"a": "x"}, 1)',
            "increment_values のキー 'a' の値は有限の数値",
        ),
        (
            'increment_values({"a": true}, 1)',
            "increment_values のキー 'a' の値は有限の数値",
        ),
        ("value_length_counts(1)", "value_length_counts に渡せるのは"),
        (
            'value_length_counts({"a": 1})',
            "value_length_counts のキー 'a' の値は文字列・リスト・辞書",
        ),
        ("total_value_length(1)", "total_value_length に渡せるのは"),
        (
            'total_value_length({"a": true})',
            "total_value_length のキー 'a' の値は文字列・リスト・辞書",
        ),
        ("longest_value_key(1)", "longest_value_key に渡せるのは"),
        ("longest_value_key({})", "空の辞書のlongest_value_keyは"),
        (
            'longest_value_key({"a": 1})',
            "longest_value_key のキー 'a' の値は文字列・リスト・辞書",
        ),
        ("shortest_value_key(1)", "shortest_value_key に渡せるのは"),
        ("shortest_value_key({})", "空の辞書のshortest_value_keyは"),
        (
            'shortest_value_key({"a": 1})',
            "shortest_value_key のキー 'a' の値は文字列・リスト・辞書",
        ),
    ],
)
def test_dict_expansion9_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_dict_expansion9_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say total_value_length({}, {});", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say slice_entries({"a": 1}, 0);', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say fill_missing_keys({}, ["a"]);', capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_dict_expansion9(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "slice_entries" in out
    assert "shortest_value_key" in out
