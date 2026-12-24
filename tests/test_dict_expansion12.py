"""Phase 147 辞書の拡充 12 のテスト（#147）。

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


# 📌 3 等分の組
def test_third_entries(capsys):
    out = _run(
        'say first_third_entries('
        '{"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7});'
        'say middle_third_entries('
        '{"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7});'
        'say last_third_entries('
        '{"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7});'
        'say first_third_entries({"a": 1, "b": 2});'
        'say middle_third_entries({"a": 1, "b": 2});'
        'say last_third_entries({"a": 1, "b": 2});'
        "say first_third_entries({});"
        "say middle_third_entries({});"
        "say last_third_entries({});"
        'add stock = {"a": 1, "b": 2, "c": 3};'
        "say middle_third_entries(stock);"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
        'AURORA: {"d": 4, "e": 5}\n'
        'AURORA: {"f": 6, "g": 7}\n'
        'AURORA: {"a": 1}\n'
        'AURORA: {"b": 2}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        "AURORA: {}\n"
        "AURORA: {}\n"
        'AURORA: {"b": 2}\n'
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
    )


# 📌 小さい・大きい組の取り除きと保持
def test_drop_keep_entries(capsys):
    out = _run(
        'say drop_smallest_entries({"a": 3, "b": 1, "c": 4, "d": 1, "e": 5}, 2);'
        'say drop_largest_entries({"a": 3, "b": 1, "c": 4, "d": 1, "e": 5}, 2);'
        'say keep_smallest_entries({"a": 3, "b": 1, "c": 4, "d": 1, "e": 5}, 3);'
        'say keep_largest_entries({"a": 3, "b": 1, "c": 4, "d": 1, "e": 5}, 3);'
        'say drop_smallest_entries({"a": "b", "b": "a", "c": "c"}, 1);'
        'say keep_largest_entries({"a": "b", "b": "a", "c": "c"}, 2);'
        'say drop_smallest_entries({"a": 1}, 0);'
        'say keep_smallest_entries({"a": 1}, 0);'
        "say drop_largest_entries({}, 0);"
        "say keep_largest_entries({}, 0);",
        capsys,
    )

    assert out == (
        'AURORA: {"a": 3, "c": 4, "e": 5}\n'
        'AURORA: {"a": 3, "b": 1, "d": 1}\n'
        'AURORA: {"b": 1, "d": 1, "a": 3}\n'
        'AURORA: {"e": 5, "c": 4, "a": 3}\n'
        'AURORA: {"a": "b", "c": "c"}\n'
        'AURORA: {"c": "c", "a": "b"}\n'
        'AURORA: {"a": 1}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        "AURORA: {}\n"
    )


# 📌 隣り合う値の絶対差と範囲の降順
def test_adjacent_differences_reverse_sort(capsys):
    out = _run(
        'say adjacent_value_differences({"a": 2, "b": 6, "c": 3, "d": 3});'
        'say adjacent_value_differences({"a": 1.5, "b": -2});'
        'say adjacent_value_differences({"a": 1});'
        "say adjacent_value_differences({});"
        'say reverse_sort_range_entries('
        '{"a": 9, "b": 3, "c": 1, "d": 2, "e": 8}, 1, 4);'
        'say reverse_sort_range_entries({"a": "b", "b": "a", "c": "c"}, 0, 3);'
        'say reverse_sort_range_entries({"a": 1, "b": 2}, 0, 0);'
        "say reverse_sort_range_entries({}, 0, 0);",
        capsys,
    )

    assert out == (
        "AURORA: [4, 3, 0]\n"
        "AURORA: [3.5]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: {"a": 9, "b": 3, "d": 2, "c": 1, "e": 8}\n'
        'AURORA: {"c": "c", "a": "b", "b": "a"}\n'
        'AURORA: {"a": 1, "b": 2}\n'
        "AURORA: {}\n"
    )


# 📌 境界より上・下の件数と範囲内の組・値
def test_count_entries_values_between(capsys):
    out = _run(
        'say count_values_above({"a": 1, "b": 2, "c": 3, "d": 4}, 2);'
        'say count_values_below({"a": 1, "b": 2, "c": 3, "d": 4}, 3);'
        'say count_values_above({"a": "a", "b": "c"}, "b");'
        "say count_values_below({}, 1);"
        'say count_values_above({}, "a");'
        'say entries_between_values({"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 2, 4);'
        'say values_between_values({"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 2, 4);'
        'say entries_between_values({"a": "a", "b": "c", "c": "b"}, "b", "c");'
        "say values_between_values({}, 1, 2);"
        'say entries_between_values({}, "a", "b");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        'AURORA: {"c": 3, "d": 2, "e": 4}\n'
        "AURORA: [3, 2, 4]\n"
        'AURORA: {"b": "c", "c": "b"}\n'
        "AURORA: []\n"
        "AURORA: {}\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_dict_expansion12(capsys):
    out = _run(
        "recipe first_third_entries(stock) {"
        '  serve "自作";'
        "}"
        'say first_third_entries({"a": 1});',
        capsys,
    )

    assert out == "AURORA: 自作\n"


# 📌 範囲外・形違いは行番号付き日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("first_third_entries(1)", "first_third_entries に渡せるのは"),
        (
            'drop_smallest_entries({"a": 1}, 2)',
            "drop_smallest_entries の個数は 0 から 1 まで",
        ),
        (
            'drop_largest_entries({"a": 1}, -1)',
            "drop_largest_entries の個数は 0 から 1 まで",
        ),
        (
            'keep_smallest_entries({"a": 1, "b": "x"}, 1)',
            "keep_smallest_entries できるのは値が有限の数値だけか文字列だけの辞書",
        ),
        (
            'keep_largest_entries({"a": true}, 1)',
            "keep_largest_entries できるのは値が有限の数値だけか文字列だけの辞書",
        ),
        (
            'adjacent_value_differences({"a": "x"})',
            "adjacent_value_differences のキー 'a' の値は有限の数値",
        ),
        (
            'reverse_sort_range_entries({"a": 1}, -1, 1)',
            "reverse_sort_range_entries の開始位置は 0 以上",
        ),
        (
            'reverse_sort_range_entries({"a": 1, "b": 2}, 2, 1)',
            "reverse_sort_range_entries の開始位置は終了位置以下",
        ),
        (
            'reverse_sort_range_entries({"a": 1}, 0, 2)',
            "reverse_sort_range_entries の終了位置 2 は範囲外です",
        ),
        (
            'count_values_above({"a": 1}, "x")',
            "count_values_above の境界は値と同じ種類",
        ),
        (
            'count_values_below({"a": 1}, true)',
            "count_values_below の境界は有限の数値か文字列",
        ),
        (
            'entries_between_values({"a": 1}, 2, 1)',
            "entries_between_values の下限は上限以下",
        ),
        (
            'values_between_values({"a": "x"}, 0, 1)',
            "values_between_values の境界は値と同じ種類",
        ),
        (
            'entries_between_values({}, 0, "a")',
            "entries_between_values の境界は有限の数値か文字列",
        ),
    ],
)
def test_dict_expansion12_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_dict_expansion12_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say first_third_entries({}, {});", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say drop_smallest_entries({"a": 1});', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say entries_between_values({"a": 1}, 0);', capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_dict_expansion12(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_third_entries" in out
    assert "values_between_values" in out
