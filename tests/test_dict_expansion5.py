"""Phase 70 辞書の拡充 5 のテスト（#70）。

変換・抽出・集計まわりを、字句解析から評価まで通して確認する。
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


# 📌 並びの逆転と先頭からの抽出
def test_reverse_and_take_drop_entries(capsys):
    out = _run(
        'add stock = {"卵": 12, "牛乳": 4, "砂糖": 4};'
        "say reverse_dict(stock);"
        "say take_entries(stock, 2);"
        "say take_entries(stock, 0);"
        "say take_entries(stock, 9);"
        "say drop_entries(stock, 1);"
        "say drop_entries(stock, 9);"
        "say reverse_dict({});"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"砂糖": 4, "牛乳": 4, "卵": 12}\n'
        'AURORA: {"卵": 12, "牛乳": 4}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 4}\n'
        'AURORA: {"牛乳": 4, "砂糖": 4}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 4}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("reverse_dict([])", "reverse_dict に渡せるのは辞書だけ"),
        (
            'take_entries({"卵": 2}, -1)',
            "take_entries の個数は 0 以上",
        ),
        (
            'drop_entries({"卵": 2}, 1.5)',
            "drop_entries の個数は整数",
        ),
        (
            'take_entries({"卵": 2}, "2")',
            "take_entries の個数は数値",
        ),
    ],
)
def test_reverse_and_take_drop_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 キーの接頭辞・接尾辞
def test_filter_and_strip_key_affixes(capsys):
    out = _run(
        'say filter_key_prefix({"材料_卵": 2, "牛乳": 1}, "材料_");'
        'say filter_key_prefix({"卵": 2}, "");'
        'say filter_key_suffix({"卵個": 2, "牛乳": 1}, "個");'
        'say filter_key_suffix({"卵": 2}, "粉");'
        'say strip_key_suffix({"卵個": 2, "牛乳": 1}, "個");'
        'say strip_key_suffix({"卵": 2}, "");',
        capsys,
    )

    assert out == (
        'AURORA: {"材料_卵": 2}\n'
        'AURORA: {"卵": 2}\n'
        'AURORA: {"卵個": 2}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        'AURORA: {"卵": 2}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'filter_key_prefix({"卵": 2}, 1)',
            "filter_key_prefix の接頭辞は文字列",
        ),
        (
            'filter_key_suffix({"卵": 2}, 1)',
            "filter_key_suffix の接尾辞は文字列",
        ),
        (
            'strip_key_suffix({"個": 2}, "個")',
            "接尾辞だけのキーです",
        ),
        (
            'strip_key_suffix({"卵個": 2, "卵": 1}, "個")',
            "新しいキー '卵' が重なっています",
        ),
        (
            'strip_key_suffix({"卵": 2}, 1)',
            "strip_key_suffix の接尾辞は文字列",
        ),
    ],
)
def test_filter_and_strip_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 値ごとのキー集め
def test_keys_by_value(capsys):
    out = _run(
        'say keys_by_value({"朝": "卵", "昼": "牛乳", "夜": "卵"});'
        "say keys_by_value({});",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": ["朝", "夜"], "牛乳": ["昼"]}\n'
        "AURORA: {}\n"
    )


def test_keys_by_value_error(capsys):
    with pytest.raises(
        RuntimeError, match="keys_by_value のキー '卵' の値は文字列"
    ):
        _run('say keys_by_value({"卵": 2});', capsys)


# 📌 数値辞書の加減
def test_add_and_subtract_dicts(capsys):
    out = _run(
        'say add_dicts({"卵": 12, "牛乳": 4}, {"卵": 3, "砂糖": 1});'
        'say subtract_dicts({"卵": 12, "牛乳": 4}, '
        '{"卵": 3, "砂糖": 1});'
        "say add_dicts({}, {});"
        'say subtract_dicts({}, {"卵": 2});',
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 15, "牛乳": 4, "砂糖": 1}\n'
        'AURORA: {"卵": 9, "牛乳": 4, "砂糖": -1}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": -2}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'add_dicts({"卵": "2"}, {})',
            "add_dicts のキー '卵' の値は有限の数値",
        ),
        (
            'subtract_dicts({}, {"卵": true})',
            "subtract_dicts のキー '卵' の値は有限の数値",
        ),
        ("add_dicts({}, [])", "add_dicts に渡せるのは辞書だけ"),
    ],
)
def test_add_and_subtract_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 割合化と集計
def test_normalize_and_aggregates(capsys):
    out = _run(
        'say normalize_values({"卵": 3, "牛乳": 1});'
        'say normalize_values({"卵": 0, "牛乳": 2});'
        'say range_values({"卵": 12, "牛乳": 4, "砂糖": 4});'
        'say range_values({"卵": 2});'
        'say variance_values({"卵": 2, "牛乳": 4, "粉": 6});'
        'say stddev_values({"卵": 2, "牛乳": 4, "粉": 6});'
        'say variance_values({"卵": 2});'
        'say stddev_values({"卵": 2, "牛乳": 2});',
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 0.75, "牛乳": 0.25}\n'
        'AURORA: {"卵": 0.0, "牛乳": 1.0}\n'
        "AURORA: 8\n"
        "AURORA: 0\n"
        "AURORA: 2.6666666666666665\n"
        "AURORA: 1.632993161855452\n"
        "AURORA: 0.0\n"
        "AURORA: 0.0\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("normalize_values({})", "空の辞書は割合に直せません"),
        (
            'normalize_values({"卵": -1, "牛乳": 2})',
            "normalize_values のキー '卵' の値は 0 以上",
        ),
        (
            'normalize_values({"卵": 0, "牛乳": 0})',
            "合計が 0 の辞書は割合に直せません",
        ),
        (
            'normalize_values({"卵": "2"})',
            "normalize_values のキー '卵' の値は有限の数値",
        ),
        ("range_values({})", "空の辞書の値の幅は求められません"),
        (
            "variance_values({})",
            "空の辞書の分散は求められません",
        ),
        (
            "stddev_values({})",
            "空の辞書の標準偏差は求められません",
        ),
        (
            'range_values({"卵": true})',
            "range_values のキー '卵' の値は有限の数値",
        ),
    ],
)
def test_normalize_and_aggregate_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数と try / rescue
def test_arity_and_rescue(capsys):
    out = _run(
        "try { say reverse_dict(); } rescue problem {"
        ' say "個数が違います"; }'
        "try { say add_dicts({}); } rescue problem {"
        ' say "個数が違います"; }',
        capsys,
    )

    assert out == "AURORA: 個数が違います\nAURORA: 個数が違います\n"


# 📌 同名レシピ優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe reverse_dict(dict) { serve "自前"; }'
        'say reverse_dict({"卵": 2});',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_dict_expansion5(monkeypatch, capsys):
    answers = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(answers)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "reverse_dict" in out
    assert "stddev_values" in out
