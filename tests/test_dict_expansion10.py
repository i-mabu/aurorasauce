"""Phase 125 辞書の拡充 10 のテスト（#125）。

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


# 📌 しきい値以上・以下でのキー検索
def test_keys_at_least_at_most_value(capsys):
    out = _run(
        'say keys_at_least_value({"a": 1, "b": 5, "c": 3}, 3);'
        'say keys_at_most_value({"a": 1, "b": 5, "c": 3}, 3);'
        'say keys_at_least_value({"a": 1.5, "b": -2}, 0);'
        'say keys_at_most_value({"a": 1.5, "b": -2}, 0);'
        "say keys_at_least_value({}, 0);"
        "say keys_at_most_value({}, 0);",
        capsys,
    )

    assert out == (
        'AURORA: ["b", "c"]\n'
        'AURORA: ["a", "c"]\n'
        'AURORA: ["a"]\n'
        'AURORA: ["b"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 中央・間隔ごとの組の抽出と範囲の逆順
def test_center_every_nth_reverse_range_entries(capsys):
    out = _run(
        'say center_entries({"a": 1, "b": 2, "c": 3});'
        'say center_entries({"a": 1, "b": 2, "c": 3, "d": 4});'
        'say center_entries({"a": 1});'
        'say every_nth_entry({"a": 1, "b": 2, "c": 3, "d": 4}, 2);'
        'say every_nth_entry({"a": 1, "b": 2}, 1);'
        'say every_nth_entry({"a": 1, "b": 2}, 5);'
        "say every_nth_entry({}, 2);"
        "say reverse_range_entries("
        '{"a": 1, "b": 2, "c": 3, "d": 4}, 1, 3);'
        'say reverse_range_entries({"a": 1, "b": 2}, 0, 0);'
        'say reverse_range_entries({"a": 1, "b": 2}, 0, 2);'
        "say reverse_range_entries({}, 0, 0);"
        'add stock = {"a": 1, "b": 2, "c": 3};'
        "say center_entries(stock);"
        "say reverse_range_entries(stock, 0, 3);"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"b": 2}\n'
        'AURORA: {"b": 2, "c": 3}\n'
        'AURORA: {"a": 1}\n'
        'AURORA: {"a": 1, "c": 3}\n'
        'AURORA: {"a": 1, "b": 2}\n'
        'AURORA: {"a": 1}\n'
        "AURORA: {}\n"
        'AURORA: {"a": 1, "c": 3, "b": 2, "d": 4}\n'
        'AURORA: {"a": 1, "b": 2}\n'
        'AURORA: {"b": 2, "a": 1}\n'
        "AURORA: {}\n"
        'AURORA: {"b": 2}\n'
        'AURORA: {"c": 3, "b": 2, "a": 1}\n'
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
    )


# 📌 文字列値の囲みと数値の変換
def test_wrap_negate_absolute_reciprocal_values(capsys):
    out = _run(
        'say wrap_values({"a": "x", "b": "y"}, "【", "】");'
        'say wrap_values({"a": "x"}, "", "!");'
        'say wrap_values({}, "【", "】");'
        'say negate_values({"a": 2, "b": -3.5, "c": 0});'
        'say absolute_values({"a": 2, "b": -3.5, "c": 0});'
        'say reciprocal_values({"a": 2, "b": -4, "c": 0.5});'
        "say negate_values({});"
        "say absolute_values({});"
        "say reciprocal_values({});",
        capsys,
    )

    assert out == (
        'AURORA: {"a": "【x】", "b": "【y】"}\n'
        'AURORA: {"a": "x!"}\n'
        "AURORA: {}\n"
        'AURORA: {"a": -2, "b": 3.5, "c": 0}\n'
        'AURORA: {"a": 2, "b": 3.5, "c": 0}\n'
        'AURORA: {"a": 0.5, "b": -0.25, "c": 2.0}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        "AURORA: {}\n"
    )


# 📌 正・負・0 の件数と値の長さの平均
def test_count_signs_and_average_value_length(capsys):
    out = _run(
        'say count_positive_values({"a": 2, "b": -3, "c": 0, "d": 0.5});'
        'say count_negative_values({"a": 2, "b": -3, "c": 0});'
        'say count_zero_values({"a": 2, "b": 0, "c": 0.0});'
        "say count_positive_values({});"
        "say count_negative_values({});"
        "say count_zero_values({});"
        'say average_value_length({"a": "xy", "b": [1, 2, 3]});'
        'say average_value_length({"a": "x"});'
        'say average_value_length({"a": "", "b": {"c": 1}});',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 2.5\n"
        "AURORA: 1.0\n"
        "AURORA: 0.5\n"
    )


# 📌 同名のレシピが優先される
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe negate_values(dict) {"
        '  serve "自前";'
        "}"
        'say negate_values({"a": 1});',
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 範囲外の指定や形の違う入力は行番号付きエラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("keys_at_least_value(1, 0)", "keys_at_least_value に渡せるのは"),
        (
            'keys_at_least_value({"a": 1}, "0")',
            "keys_at_least_value のしきい値は有限の数値",
        ),
        (
            'keys_at_least_value({"a": "x"}, 0)',
            "keys_at_least_value のキー 'a' の値は有限の数値",
        ),
        (
            'keys_at_most_value({"a": true}, 0)',
            "keys_at_most_value のキー 'a' の値は有限の数値",
        ),
        (
            'keys_at_most_value({"a": 1}, true)',
            "keys_at_most_value のしきい値は有限の数値",
        ),
        ("center_entries(1)", "center_entries に渡せるのは"),
        ("center_entries({})", "空の辞書のcenter_entriesは"),
        ("every_nth_entry(1, 2)", "every_nth_entry に渡せるのは"),
        (
            'every_nth_entry({"a": 1}, 0)',
            "every_nth_entry の間隔は 1 以上",
        ),
        (
            'every_nth_entry({"a": 1}, 1.5)',
            "every_nth_entry の間隔は整数",
        ),
        (
            "reverse_range_entries(1, 0, 1)",
            "reverse_range_entries に渡せるのは",
        ),
        (
            'reverse_range_entries({"a": 1}, -1, 1)',
            "reverse_range_entries の開始位置は 0 以上",
        ),
        (
            'reverse_range_entries({"a": 1, "b": 2}, 2, 1)',
            "reverse_range_entries の開始位置は終了位置以下",
        ),
        (
            'reverse_range_entries({"a": 1}, 0, 2)',
            "reverse_range_entries の終了位置 2 は範囲外です",
        ),
        (
            'reverse_range_entries({"a": 1}, 0, 1.5)',
            "reverse_range_entries の終了位置は整数",
        ),
        ('wrap_values(1, "【", "】")', "wrap_values に渡せるのは"),
        (
            'wrap_values({"a": "x"}, 1, "】")',
            "wrap_values の前に付ける文字列は文字列",
        ),
        (
            'wrap_values({"a": "x"}, "【", 1)',
            "wrap_values の後ろに付ける文字列は文字列",
        ),
        (
            'wrap_values({"a": 1}, "【", "】")',
            "wrap_values のキー 'a' の値は文字列",
        ),
        ("negate_values(1)", "negate_values に渡せるのは"),
        (
            'negate_values({"a": "x"})',
            "negate_values のキー 'a' の値は有限の数値",
        ),
        (
            'absolute_values({"a": true})',
            "absolute_values のキー 'a' の値は有限の数値",
        ),
        (
            'reciprocal_values({"a": 0})',
            "reciprocal_values のキー 'a' の値は 0 ではない数値",
        ),
        (
            'reciprocal_values({"a": power(10, -320)})',
            "reciprocal_values のキー 'a' の結果が大きすぎます",
        ),
        (
            'count_positive_values({"a": "x"})',
            "count_positive_values のキー 'a' の値は有限の数値",
        ),
        (
            'count_negative_values({"a": true})',
            "count_negative_values のキー 'a' の値は有限の数値",
        ),
        ("count_zero_values(1)", "count_zero_values に渡せるのは"),
        ("average_value_length(1)", "average_value_length に渡せるのは"),
        ("average_value_length({})", "空の辞書の平均は"),
        (
            'average_value_length({"a": 1})',
            "average_value_length のキー 'a' の値は文字列・リスト・辞書",
        ),
    ],
)
def test_dict_expansion10_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_dict_expansion10_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say center_entries({}, {});", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say keys_at_least_value({"a": 1});', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say wrap_values({"a": "x"}, "【");', capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_dict_expansion10(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "keys_at_least_value" in out
    assert "average_value_length" in out
