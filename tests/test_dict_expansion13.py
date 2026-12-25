"""Phase 158 辞書の拡充 13 のテスト（#158）。

抽出・集計まわりを、字句解析から評価まで通して確認する。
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


# 📌 4 等分の組
def test_quarter_entries(capsys):
    out = _run(
        'say first_quarter_entries('
        '{"a": 1, "b": 2, "c": 3, "d": 4, "e": 5,'
        ' "f": 6, "g": 7, "h": 8, "i": 9});'
        'say second_quarter_entries('
        '{"a": 1, "b": 2, "c": 3, "d": 4, "e": 5,'
        ' "f": 6, "g": 7, "h": 8, "i": 9});'
        'say third_quarter_entries('
        '{"a": 1, "b": 2, "c": 3, "d": 4, "e": 5,'
        ' "f": 6, "g": 7, "h": 8, "i": 9});'
        'say fourth_quarter_entries('
        '{"a": 1, "b": 2, "c": 3, "d": 4, "e": 5,'
        ' "f": 6, "g": 7, "h": 8, "i": 9});'
        'say first_quarter_entries({"a": 1, "b": 2});'
        'say second_quarter_entries({"a": 1, "b": 2});'
        'say third_quarter_entries({"a": 1, "b": 2});'
        'say fourth_quarter_entries({"a": 1, "b": 2});'
        "say first_quarter_entries({});"
        "say fourth_quarter_entries({});"
        'add stock = {"a": 1, "b": 2, "c": 3, "d": 4};'
        "say third_quarter_entries(stock);"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
        'AURORA: {"d": 4, "e": 5}\n'
        'AURORA: {"f": 6, "g": 7}\n'
        'AURORA: {"h": 8, "i": 9}\n'
        'AURORA: {"a": 1}\n'
        'AURORA: {"b": 2}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        "AURORA: {}\n"
        "AURORA: {}\n"
        'AURORA: {"c": 3}\n'
        'AURORA: {"a": 1, "b": 2, "c": 3, "d": 4}\n'
    )


# 📌 境界以上・以下の件数と境界より上・下の組・値
def test_count_entries_values_bound(capsys):
    out = _run(
        'say count_values_at_least({"a": 1, "b": 2, "c": 3, "d": 4}, 2);'
        'say count_values_at_most({"a": 1, "b": 2, "c": 3, "d": 4}, 3);'
        'say count_values_at_least({"a": "a", "b": "c"}, "b");'
        'say count_values_at_most({"a": "a", "b": "c"}, "b");'
        "say count_values_at_least({}, 1);"
        'say count_values_at_most({}, "a");'
        'say entries_above_values('
        '{"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 2);'
        'say entries_below_values('
        '{"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 4);'
        'say values_above_values('
        '{"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 2);'
        'say values_below_values('
        '{"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 4);'
        'say entries_above_values({"a": "a", "b": "c", "c": "b"}, "b");'
        'say values_below_values({"a": "a", "b": "c", "c": "b"}, "b");'
        "say entries_above_values({}, 1);"
        'say values_below_values({}, "a");',
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        'AURORA: {"a": 5, "c": 3, "e": 4}\n'
        'AURORA: {"b": 1, "c": 3, "d": 2}\n'
        "AURORA: [5, 3, 4]\n"
        "AURORA: [1, 3, 2]\n"
        'AURORA: {"b": "c"}\n'
        'AURORA: ["a"]\n'
        "AURORA: {}\n"
        "AURORA: []\n"
    )


# 📌 隣り合う値の大きい方・小さい方と平均
def test_adjacent_value_extremes_averages(capsys):
    out = _run(
        'say adjacent_value_maxima({"a": 2, "b": 6, "c": 3, "d": 3});'
        'say adjacent_value_minima({"a": 2, "b": 6, "c": 3, "d": 3});'
        'say adjacent_value_averages({"a": 2, "b": 6, "c": 3, "d": 3});'
        'say adjacent_value_maxima({"a": "b", "b": "a", "c": "c"});'
        'say adjacent_value_minima({"a": "b", "b": "a", "c": "c"});'
        'say adjacent_value_averages({"a": 1.5, "b": -2});'
        'say adjacent_value_maxima({"a": 1});'
        'say adjacent_value_minima({"a": 1});'
        'say adjacent_value_averages({"a": 1});'
        "say adjacent_value_maxima({});"
        "say adjacent_value_minima({});"
        "say adjacent_value_averages({});",
        capsys,
    )

    assert out == (
        "AURORA: [6, 6, 3]\n"
        "AURORA: [2, 3, 3]\n"
        "AURORA: [4.0, 4.5, 3.0]\n"
        'AURORA: ["b", "c"]\n'
        'AURORA: ["a", "a"]\n'
        "AURORA: [-0.25]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_dict_expansion13(capsys):
    out = _run(
        "recipe first_quarter_entries(stock) {"
        '  serve "自作";'
        "}"
        'say first_quarter_entries({"a": 1});',
        capsys,
    )

    assert out == "AURORA: 自作\n"


# 📌 範囲外・形違いは行番号付き日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "first_quarter_entries(1)",
            "first_quarter_entries に渡せるのは",
        ),
        (
            'count_values_at_least({"a": 1}, "x")',
            "count_values_at_least の境界は値と同じ種類",
        ),
        (
            'count_values_at_most({"a": 1}, true)',
            "count_values_at_most の境界は有限の数値か文字列",
        ),
        (
            'entries_above_values({"a": 1, "b": "x"}, 0)',
            "entries_above_values できるのは値が有限の数値だけか文字列だけの辞書",
        ),
        (
            'entries_below_values({"a": true}, 0)',
            "entries_below_values できるのは値が有限の数値だけか文字列だけの辞書",
        ),
        (
            'values_above_values({"a": "x"}, 0)',
            "values_above_values の境界は値と同じ種類",
        ),
        (
            'values_below_values({"a": 1}, "x")',
            "values_below_values の境界は値と同じ種類",
        ),
        (
            'adjacent_value_maxima({"a": 1, "b": "x"})',
            "adjacent_value_maxima できるのは値が有限の数値だけか文字列だけの辞書",
        ),
        (
            'adjacent_value_minima({"a": true})',
            "adjacent_value_minima できるのは値が有限の数値だけか文字列だけの辞書",
        ),
        (
            'adjacent_value_averages({"a": "x"})',
            "adjacent_value_averages のキー 'a' の値は有限の数値",
        ),
    ],
)
def test_dict_expansion13_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_dict_expansion13_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say first_quarter_entries({}, {});", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say count_values_at_least({"a": 1});', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say entries_above_values({"a": 1}, 0, 1);', capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_dict_expansion13(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_quarter_entries" in out
    assert "adjacent_value_averages" in out
