"""Phase 136 辞書の拡充 11 のテスト（#136）。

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


# 📌 前半・後半と偶数・奇数位置の組
def test_first_second_half_even_odd_entries(capsys):
    out = _run(
        'say first_half_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5});'
        'say second_half_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5});'
        'say first_half_entries({"a": 1, "b": 2, "c": 3, "d": 4});'
        'say second_half_entries({"a": 1, "b": 2, "c": 3, "d": 4});'
        "say first_half_entries({});"
        "say second_half_entries({});"
        'say even_index_entries({"a": 10, "b": 20, "c": 30, "d": 40, "e": 50});'
        'say odd_index_entries({"a": 10, "b": 20, "c": 30, "d": 40, "e": 50});'
        "say even_index_entries({});"
        "say odd_index_entries({});"
        'add stock = {"a": 1, "b": 2, "c": 3};'
        "say first_half_entries(stock);"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
        'AURORA: {"d": 4, "e": 5}\n'
        'AURORA: {"a": 1, "b": 2}\n'
        'AURORA: {"c": 3, "d": 4}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        'AURORA: {"a": 10, "c": 30, "e": 50}\n'
        'AURORA: {"b": 20, "d": 40}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        'AURORA: {"a": 1, "b": 2}\n'
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
    )


# 📌 最小・最大の組の取り除き
def test_remove_min_max_entry(capsys):
    out = _run(
        'say remove_min_entry({"a": 3, "b": 1, "c": 2, "d": 1});'
        'say remove_max_entry({"a": 3, "b": 5, "c": 2, "d": 5});'
        'say remove_min_entry({"a": "b", "b": "a", "c": "c"});'
        'say remove_max_entry({"a": "b", "b": "a", "c": "c"});'
        'say remove_min_entry({"a": 1});'
        'say remove_max_entry({"a": 1.5, "b": -2});',
        capsys,
    )

    assert out == (
        'AURORA: {"a": 3, "c": 2, "d": 1}\n'
        'AURORA: {"a": 3, "c": 2, "d": 5}\n'
        'AURORA: {"a": "b", "c": "c"}\n'
        'AURORA: {"a": "b", "b": "a"}\n'
        "AURORA: {}\n"
        'AURORA: {"b": -2}\n'
    )


# 📌 範囲の並び替えと回転
def test_sort_rotate_range_entries(capsys):
    out = _run(
        'say sort_range_entries({"a": 9, "b": 3, "c": 1, "d": 2, "e": 8}, 1, 4);'
        'say sort_range_entries({"a": "c", "b": "a", "c": "b"}, 0, 3);'
        'say sort_range_entries({"a": 2, "b": 1, "c": 1}, 0, 3);'
        'say sort_range_entries({"a": 1, "b": 2}, 0, 0);'
        "say sort_range_entries({}, 0, 0);"
        'say rotate_range_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}, 1, 4, 1);'
        'say rotate_range_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}, 1, 4, -1);'
        'say rotate_range_entries({"a": 1, "b": 2, "c": 3}, 0, 3, 4);'
        'say rotate_range_entries({"a": 1, "b": 2}, 1, 1, 5);'
        "say rotate_range_entries({}, 0, 0, 1);",
        capsys,
    )

    assert out == (
        'AURORA: {"a": 9, "c": 1, "d": 2, "b": 3, "e": 8}\n'
        'AURORA: {"b": "a", "c": "b", "a": "c"}\n'
        'AURORA: {"b": 1, "c": 1, "a": 2}\n'
        'AURORA: {"a": 1, "b": 2}\n'
        "AURORA: {}\n"
        'AURORA: {"a": 1, "c": 3, "d": 4, "b": 2, "e": 5}\n'
        'AURORA: {"a": 1, "d": 4, "b": 2, "c": 3, "e": 5}\n'
        'AURORA: {"b": 2, "c": 3, "a": 1}\n'
        'AURORA: {"a": 1, "b": 2}\n'
        "AURORA: {}\n"
    )


# 📌 範囲内の値のキーと件数
def test_keys_count_values_between(capsys):
    out = _run(
        'say keys_between_values({"a": 1, "b": 2, "c": 3, "d": 4}, 2, 3);'
        'say count_values_between({"a": 1, "b": 2, "c": 3, "d": 4}, 2, 3);'
        'say keys_between_values({"a": 1.5, "b": -2, "c": 0}, -2, 0);'
        'say count_values_between({"a": 1.5, "b": -2, "c": 0}, 2, 3);'
        "say keys_between_values({}, 0, 1);"
        "say count_values_between({}, 0, 1);",
        capsys,
    )

    assert out == (
        'AURORA: ["b", "c"]\n'
        "AURORA: 2\n"
        'AURORA: ["b", "c"]\n'
        "AURORA: 0\n"
        "AURORA: []\n"
        "AURORA: 0\n"
    )


# 📌 値の 2 乗・平方根・符号への変換
def test_square_sqrt_sign_values(capsys):
    out = _run(
        'say square_values({"a": 3, "b": -2, "c": 1.5});'
        'say sqrt_values({"a": 9, "b": 0, "c": 2});'
        'say sign_values({"a": 5, "b": 0, "c": -3, "d": 0.5});'
        "say square_values({});"
        "say sqrt_values({});"
        "say sign_values({});",
        capsys,
    )

    assert out == (
        'AURORA: {"a": 9, "b": 4, "c": 2.25}\n'
        'AURORA: {"a": 3.0, "b": 0.0, "c": 1.4142135623730951}\n'
        'AURORA: {"a": 1, "b": 0, "c": -1, "d": 1}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        "AURORA: {}\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_dict_expansion11(capsys):
    out = _run(
        "recipe sign_values(stock) {"
        '  serve "自家製";'
        "}"
        'say sign_values({"a": 1});',
        capsys,
    )

    assert "自家製" in out


# 📌 範囲外の指定や形の違う入力は行番号付きエラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("first_half_entries(1)", "first_half_entries に渡せるのは"),
        ("second_half_entries(1)", "second_half_entries に渡せるのは"),
        ("even_index_entries(1)", "even_index_entries に渡せるのは"),
        ("odd_index_entries(1)", "odd_index_entries に渡せるのは"),
        ("remove_min_entry(1)", "remove_min_entry に渡せるのは"),
        ("remove_min_entry({})", "空の辞書には remove_min_entry"),
        ("remove_max_entry({})", "空の辞書には remove_max_entry"),
        (
            'remove_min_entry({"a": 1, "b": "x"})',
            "remove_min_entry できるのは値が有限の数値だけか文字列だけの辞書",
        ),
        (
            'remove_max_entry({"a": true})',
            "remove_max_entry できるのは値が有限の数値だけか文字列だけの辞書",
        ),
        (
            "sort_range_entries(1, 0, 1)",
            "sort_range_entries に渡せるのは",
        ),
        (
            'sort_range_entries({"a": 1}, -1, 1)',
            "sort_range_entries の開始位置は 0 以上",
        ),
        (
            'sort_range_entries({"a": 1, "b": 2}, 2, 1)',
            "sort_range_entries の開始位置は終了位置以下",
        ),
        (
            'sort_range_entries({"a": 1}, 0, 2)',
            "sort_range_entries の終了位置 2 は範囲外です",
        ),
        (
            'sort_range_entries({"a": 1}, 0, 1.5)',
            "sort_range_entries の終了位置は整数",
        ),
        (
            'sort_range_entries({"a": 1, "b": "x"}, 0, 2)',
            "sort_range_entries できるのは値が有限の数値だけか文字列だけの辞書",
        ),
        (
            "rotate_range_entries(1, 0, 1, 1)",
            "rotate_range_entries に渡せるのは",
        ),
        (
            'rotate_range_entries({"a": 1}, -1, 1, 1)',
            "rotate_range_entries の開始位置は 0 以上",
        ),
        (
            'rotate_range_entries({"a": 1, "b": 2}, 2, 1, 1)',
            "rotate_range_entries の開始位置は終了位置以下",
        ),
        (
            'rotate_range_entries({"a": 1}, 0, 2, 1)',
            "rotate_range_entries の終了位置 2 は範囲外です",
        ),
        (
            'rotate_range_entries({"a": 1}, 0, 1, 1.5)',
            "rotate_range_entries のずらす数は整数",
        ),
        (
            'keys_between_values({"a": 1}, "0", 1)',
            "keys_between_values の下限と上限は有限の数値",
        ),
        (
            'keys_between_values({"a": 1}, 2, 1)',
            "keys_between_values の下限は上限以下",
        ),
        (
            'keys_between_values({"a": "x"}, 0, 1)',
            "keys_between_values のキー 'a' の値は有限の数値",
        ),
        (
            'count_values_between({"a": 1}, 0, true)',
            "count_values_between の下限と上限は有限の数値",
        ),
        (
            'count_values_between({"a": true}, 0, 1)',
            "count_values_between のキー 'a' の値は有限の数値",
        ),
        ("square_values(1)", "square_values に渡せるのは"),
        (
            'square_values({"a": "x"})',
            "square_values のキー 'a' の値は有限の数値",
        ),
        (
            'square_values({"a": power(10.0, 200)})',
            "square_values のキー 'a' の結果が大きすぎます",
        ),
        (
            'sqrt_values({"a": -1})',
            "sqrt_values のキー 'a' の値は 0 以上の数値",
        ),
        (
            'sqrt_values({"a": true})',
            "sqrt_values のキー 'a' の値は有限の数値",
        ),
        (
            'sign_values({"a": "x"})',
            "sign_values のキー 'a' の値は有限の数値",
        ),
    ],
)
def test_dict_expansion11_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_dict_expansion11_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say first_half_entries({}, {});", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say keys_between_values({"a": 1}, 0);', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say rotate_range_entries({"a": 1}, 0, 1);', capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_dict_expansion11(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_half_entries" in out
    assert "sign_values" in out
