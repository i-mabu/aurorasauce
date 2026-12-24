"""Phase 92 辞書の拡充 7 のテスト（#92）。

検索・変換・集計まわりを、字句解析から評価まで通して確認する。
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


# 📌 型・値による検索と重複の判定
def test_search_by_type_and_value(capsys):
    out = _run(
        'add stock = {"卵": 12, "牛乳": 4, "砂糖": 4, '
        '"名前": "朝", "冷蔵": true};'
        'say keys_with_type(stock, "数値");'
        'say keys_with_type(stock, "文字列");'
        'say keys_with_type(stock, "真偽値");'
        'say keys_with_type(stock, "リスト");'
        "say entry_with_value(stock, 4);"
        "say last_entry_with_value(stock, 4);"
        "say entry_with_value(stock, 9);"
        "say last_entry_with_value(stock, 9);"
        "say count_entries_with_value(stock, 4);"
        "say count_entries_with_value(stock, 9);"
        "say has_duplicate_values(stock);"
        'say has_duplicate_values({"卵": 1, "牛乳": 1.0});'
        'say has_duplicate_values({"卵": 1, "牛乳": true});'
        "say has_duplicate_values({});"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "砂糖"]\n'
        'AURORA: ["名前"]\n'
        'AURORA: ["冷蔵"]\n'
        "AURORA: []\n"
        'AURORA: {"key": "牛乳", "value": 4}\n'
        'AURORA: {"key": "砂糖", "value": 4}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 4, '
        '"名前": "朝", "冷蔵": true}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('keys_with_type([], "数値")', "keys_with_type に渡せるのは辞書だけ"),
        ('keys_with_type({}, "number")', "keys_with_type の型は"),
        ("entry_with_value([], 1)", "entry_with_value に渡せるのは辞書だけ"),
        (
            "last_entry_with_value([], 1)",
            "last_entry_with_value に渡せるのは辞書だけ",
        ),
        (
            "count_entries_with_value([], 1)",
            "count_entries_with_value に渡せるのは辞書だけ",
        ),
        (
            "has_duplicate_values([])",
            "has_duplicate_values に渡せるのは辞書だけ",
        ),
    ],
)
def test_search_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 値の入れ替え・組の移動・回転・キー長での並び替え
def test_swap_move_rotate_and_sort_by_key_length(capsys):
    out = _run(
        'add stock = {"卵": 12, "牛乳": 4, "砂糖": 7};'
        'say swap_keys(stock, "卵", "砂糖");'
        'say swap_keys(stock, "卵", "卵");'
        'say move_key(stock, "砂糖", 0);'
        'say move_key(stock, "卵", 2);'
        'say move_key(stock, "牛乳", 1);'
        "say rotate_entries(stock, 1);"
        "say rotate_entries(stock, -1);"
        "say rotate_entries(stock, 3);"
        "say rotate_entries(stock, 4);"
        "say rotate_entries({}, 2);"
        'say sort_dict_by_key_length({"aaa": 1, "b": 2, "cc": 3});'
        'say sort_dict_by_key_length({"aaa": 1, "b": 2, "cc": 3}, '
        '"asc");'
        'say sort_dict_by_key_length({"aaa": 1, "b": 2, "cc": 3}, '
        '"desc");'
        'say sort_dict_by_key_length({"牛乳": 1, "卵": 2, "砂糖": 3});'
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 7, "牛乳": 4, "砂糖": 12}\n'
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 7}\n'
        'AURORA: {"砂糖": 7, "卵": 12, "牛乳": 4}\n'
        'AURORA: {"牛乳": 4, "砂糖": 7, "卵": 12}\n'
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 7}\n'
        'AURORA: {"砂糖": 7, "卵": 12, "牛乳": 4}\n'
        'AURORA: {"牛乳": 4, "砂糖": 7, "卵": 12}\n'
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 7}\n'
        'AURORA: {"砂糖": 7, "卵": 12, "牛乳": 4}\n'
        "AURORA: {}\n"
        'AURORA: {"b": 2, "cc": 3, "aaa": 1}\n'
        'AURORA: {"b": 2, "cc": 3, "aaa": 1}\n'
        'AURORA: {"aaa": 1, "cc": 3, "b": 2}\n'
        'AURORA: {"卵": 2, "牛乳": 1, "砂糖": 3}\n'
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 7}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('swap_keys({"卵": 2}, 1, "卵")', "swap_keys のキーは文字列"),
        (
            'swap_keys({"卵": 2}, "卵", "牛乳")',
            "キー '牛乳' は辞書にありません",
        ),
        ('move_key({"卵": 2}, 1, 0)', "move_key のキーは文字列"),
        (
            'move_key({"卵": 2}, "牛乳", 0)',
            "キー '牛乳' は辞書にありません",
        ),
        ('move_key({"卵": 2}, "卵", -1)', "move_key の位置は 0 から 0 まで"),
        ('move_key({"卵": 2}, "卵", 1)', "move_key の位置は 0 から 0 まで"),
        ('move_key({"卵": 2}, "卵", 0.5)', "move_key の位置は整数"),
        ("rotate_entries({}, 1.5)", "rotate_entries の個数は整数"),
        (
            'sort_dict_by_key_length({}, "up")',
            "sort_dict_by_key_length の向きは",
        ),
    ],
)
def test_swap_move_rotate_sort_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 数値辞書の除算と値の範囲での絞り込み
def test_divide_dicts_and_filter_value_range(capsys):
    out = _run(
        'say divide_dicts({"卵": 12, "牛乳": 4}, '
        '{"卵": 3, "砂糖": 2});'
        "say divide_dicts({}, {});"
        'say divide_dicts({"卵": 1}, {"卵": 4});'
        'say filter_value_range({"卵": 12, "牛乳": 4, "砂糖": 7}, '
        "4, 12);"
        'say filter_value_range({"卵": 12, "牛乳": 4}, 5, 10);'
        "say filter_value_range({}, 0, 1);"
        'say filter_value_range({"朝": "卵", "夜": "牛乳", '
        '"昼": "砂糖"}, "牛", "砂糖");'
        'say filter_value_range({"朝": "卵"}, "卵", "卵");',
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 4.0}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 0.25}\n'
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 7}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        'AURORA: {"夜": "牛乳", "昼": "砂糖"}\n'
        'AURORA: {"朝": "卵"}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'divide_dicts({"卵": "12"}, {})',
            "divide_dicts のキー '卵' の値は有限の数値",
        ),
        (
            'divide_dicts({}, {"卵": true})',
            "divide_dicts のキー '卵' の値は有限の数値",
        ),
        ("divide_dicts({}, [])", "divide_dicts に渡せるのは辞書だけ"),
        (
            'divide_dicts({"卵": 1}, {"卵": 0})',
            "divide_dicts のキー '卵' は 0 で割れません",
        ),
        (
            'filter_value_range({}, 0, "1")',
            "filter_value_range の下限と上限は",
        ),
        (
            "filter_value_range({}, true, 1)",
            "filter_value_range の下限と上限は",
        ),
        (
            "filter_value_range({}, 2, 1)",
            "filter_value_range の下限は上限以下",
        ),
        (
            'filter_value_range({}, "b", "a")',
            "filter_value_range の下限は上限以下",
        ),
        (
            'filter_value_range({"卵": "12"}, 0, 20)',
            "filter_value_range のキー '卵' の値は有限の数値",
        ),
        (
            'filter_value_range({"卵": 12}, "a", "z")',
            "filter_value_range のキー '卵' の値は文字列",
        ),
    ],
)
def test_divide_and_filter_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 幾何平均と調和平均
def test_geometric_and_harmonic_mean_values(capsys):
    out = _run(
        'say geometric_mean_values({"a": 2, "b": 8});'
        'say harmonic_mean_values({"a": 2, "b": 8});'
        'say geometric_mean_values({"a": 5});'
        'say harmonic_mean_values({"a": 5});'
        'say geometric_mean_values({"a": 3, "b": 3});'
        'say harmonic_mean_values({"a": 1, "b": 2, "c": 3});',
        capsys,
    )

    assert out == (
        "AURORA: 4.0\n"
        "AURORA: 3.2\n"
        "AURORA: 5.0\n"
        "AURORA: 5.0\n"
        "AURORA: 3.0\n"
        "AURORA: 1.6363636363636365\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "geometric_mean_values({})",
            "空の辞書のgeometric_mean_valuesは求められません",
        ),
        (
            "harmonic_mean_values({})",
            "空の辞書のharmonic_mean_valuesは求められません",
        ),
        (
            'geometric_mean_values({"a": 0})',
            "geometric_mean_values のキー 'a' の値は正の数値",
        ),
        (
            'harmonic_mean_values({"a": -1})',
            "harmonic_mean_values のキー 'a' の値は正の数値",
        ),
        (
            'geometric_mean_values({"a": "2"})',
            "geometric_mean_values のキー 'a' の値は有限の数値",
        ),
        (
            'harmonic_mean_values({"a": true})',
            "harmonic_mean_values のキー 'a' の値は有限の数値",
        ),
    ],
)
def test_mean_values_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数と try / rescue
def test_arity_and_rescue(capsys):
    out = _run(
        "try { say has_duplicate_values(); } rescue problem {"
        ' say "個数が違います"; }'
        "try { say swap_keys({}, \"卵\"); } rescue problem {"
        ' say "個数が違います"; }'
        "try { say sort_dict_by_key_length({}, \"asc\", 1); } "
        "rescue problem {"
        ' say "個数が違います"; }',
        capsys,
    )

    assert out == (
        "AURORA: 個数が違います\n"
        "AURORA: 個数が違います\n"
        "AURORA: 個数が違います\n"
    )


# 📌 同名レシピ優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe rotate_entries(dict, count) { serve "自前"; }'
        'say rotate_entries({"卵": 2}, 1);',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_dict_expansion7(monkeypatch, capsys):
    answers = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(answers)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "keys_with_type" in out
    assert "harmonic_mean_values" in out
