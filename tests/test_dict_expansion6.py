"""Phase 81 辞書の拡充 6 のテスト（#81）。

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


# 📌 末尾からの抽出と組の取得
def test_last_entries_and_entry_lookup(capsys):
    out = _run(
        'add stock = {"卵": 12, "牛乳": 4, "砂糖": 4};'
        "say take_last_entries(stock, 2);"
        "say take_last_entries(stock, 0);"
        "say take_last_entries(stock, 9);"
        "say drop_last_entries(stock, 1);"
        "say drop_last_entries(stock, 0);"
        "say drop_last_entries(stock, 9);"
        "say first_entry(stock);"
        "say last_entry(stock);"
        "say entry_at(stock, 1);"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"牛乳": 4, "砂糖": 4}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 4}\n'
        'AURORA: {"卵": 12, "牛乳": 4}\n'
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 4}\n'
        "AURORA: {}\n"
        'AURORA: {"key": "卵", "value": 12}\n'
        'AURORA: {"key": "砂糖", "value": 4}\n'
        'AURORA: {"key": "牛乳", "value": 4}\n'
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 4}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "take_last_entries([], 1)",
            "take_last_entries に渡せるのは辞書だけ",
        ),
        (
            'take_last_entries({"卵": 2}, -1)',
            "take_last_entries の個数は 0 以上",
        ),
        (
            'drop_last_entries({"卵": 2}, 1.5)',
            "drop_last_entries の個数は整数",
        ),
        ("first_entry({})", "空の辞書のfirst_entryは取り出せません"),
        ("last_entry({})", "空の辞書のlast_entryは取り出せません"),
        ("entry_at({}, 0)", "空の辞書のentry_atは取り出せません"),
        (
            'entry_at({"卵": 2}, -1)',
            "entry_at の位置は 0 から 0 まで",
        ),
        (
            'entry_at({"卵": 2}, 1)',
            "entry_at の位置は 0 から 0 まで",
        ),
        (
            'entry_at({"卵": 2}, "0")',
            "entry_at の位置は数値",
        ),
    ],
)
def test_last_entries_and_entry_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 キーの部分一致とキー一覧からの作成
def test_filter_contains_and_dict_from_keys(capsys):
    out = _run(
        'say filter_key_contains({"材料_卵": 2, "牛乳": 1}, "材料");'
        'say filter_key_contains({"卵": 2}, "");'
        'say filter_key_contains({"卵": 2}, "粉");'
        'say dict_from_keys(["卵", "牛乳"], 0);'
        "say dict_from_keys([], true);",
        capsys,
    )

    assert out == (
        'AURORA: {"材料_卵": 2}\n'
        'AURORA: {"卵": 2}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 0, "牛乳": 0}\n'
        "AURORA: {}\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'filter_key_contains({"卵": 2}, 1)',
            "filter_key_contains の部分は文字列",
        ),
        (
            'dict_from_keys("卵", 0)',
            "dict_from_keys のキーは文字列のリスト",
        ),
        (
            "dict_from_keys([1], 0)",
            "dict_from_keys のキーの 1 番目は文字列",
        ),
        (
            'dict_from_keys(["卵", "卵"], 0)',
            "dict_from_keys のキー '卵' が重なっています",
        ),
    ],
)
def test_filter_and_from_keys_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 数値辞書の乗算
def test_multiply_dicts(capsys):
    out = _run(
        'say multiply_dicts({"卵": 12, "牛乳": 4}, '
        '{"卵": 2, "砂糖": 3});'
        "say multiply_dicts({}, {});"
        'say multiply_dicts({"卵": 1.5}, {"卵": 2});',
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 24}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 3.0}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'multiply_dicts({"卵": "2"}, {})',
            "multiply_dicts のキー '卵' の値は有限の数値",
        ),
        (
            'multiply_dicts({}, {"卵": true})',
            "multiply_dicts のキー '卵' の値は有限の数値",
        ),
        ("multiply_dicts({}, [])", "multiply_dicts に渡せるのは辞書だけ"),
    ],
)
def test_multiply_dicts_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 範囲への収めと丸め
def test_clamp_and_round_values(capsys):
    out = _run(
        'say clamp_values({"卵": 12, "牛乳": 4, "砂糖": 7}, 5, 10);'
        "say clamp_values({}, 0, 1);"
        'say clamp_values({"卵": 2}, 2, 2);'
        'say round_values({"卵": 1.5, "牛乳": 2.4});'
        'say round_values({"卵": 1.005, "牛乳": 2}, 2);'
        'say round_values({"卵": 125, "牛乳": 2.5}, -1);'
        "say round_values({}, 2);",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 10, "牛乳": 5, "砂糖": 7}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 2}\n'
        'AURORA: {"卵": 2.0, "牛乳": 2.0}\n'
        'AURORA: {"卵": 1.01, "牛乳": 2}\n'
        'AURORA: {"卵": 130, "牛乳": 0}\n'
        "AURORA: {}\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'clamp_values({"卵": "2"}, 0, 1)',
            "clamp_values のキー '卵' の値は有限の数値",
        ),
        (
            'clamp_values({"卵": 2}, "0", 1)',
            "clamp_values の下限は有限の数値",
        ),
        (
            'clamp_values({"卵": 2}, 0, true)',
            "clamp_values の上限は有限の数値",
        ),
        (
            'clamp_values({"卵": 2}, 3, 1)',
            "clamp_values の下限は上限以下",
        ),
        (
            'round_values({"卵": true})',
            "round_values のキー '卵' の値は有限の数値",
        ),
        (
            'round_values({"卵": 2}, 1.5)',
            "round_values の桁数は整数",
        ),
        (
            'round_values({"卵": 2}, 101)',
            "round_values の桁数は -100 から 100 まで",
        ),
        (
            'round_values({"卵": 2}, -101)',
            "round_values の桁数は -100 から 100 まで",
        ),
    ],
)
def test_clamp_and_round_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 累積・順位・値の種類
def test_cumulative_rank_and_distinct_values(capsys):
    out = _run(
        'say cumulative_values({"卵": 12, "牛乳": 4, "砂糖": 4});'
        "say cumulative_values({});"
        'say rank_values({"卵": 12, "牛乳": 4, "砂糖": 4, "塩": 1});'
        "say rank_values({});"
        'say distinct_values({"朝": "卵", "昼": 1, "夜": 1.0, '
        '"夕": true, "深夜": "卵"});'
        "say distinct_values({});",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 12, "牛乳": 16, "砂糖": 20}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 1, "牛乳": 2, "砂糖": 2, "塩": 4}\n'
        "AURORA: {}\n"
        'AURORA: ["卵", 1, true]\n'
        "AURORA: []\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'cumulative_values({"卵": "2"})',
            "cumulative_values のキー '卵' の値は有限の数値",
        ),
        (
            'rank_values({"卵": true})',
            "rank_values のキー '卵' の値は有限の数値",
        ),
        (
            "distinct_values([])",
            "distinct_values に渡せるのは辞書だけ",
        ),
    ],
)
def test_cumulative_rank_distinct_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数と try / rescue
def test_arity_and_rescue(capsys):
    out = _run(
        "try { say first_entry(); } rescue problem {"
        ' say "個数が違います"; }'
        "try { say clamp_values({}, 0); } rescue problem {"
        ' say "個数が違います"; }'
        "try { say round_values({}, 1, 2); } rescue problem {"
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
        'recipe first_entry(dict) { serve "自前"; }'
        'say first_entry({"卵": 2});',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_dict_expansion6(monkeypatch, capsys):
    answers = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(answers)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "take_last_entries" in out
    assert "distinct_values" in out
