"""Phase 59 辞書の拡充 4 のテスト（#59）。

変換・集計・検索まわりを、字句解析から評価まで通して確認する。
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


# 📌 キーの変換
def test_map_keys(capsys):
    out = _run(
        'say map_keys({"Egg": 2, "Milk": 1}, "lower");'
        'say map_keys({"egg": 2}, "upper");'
        'say map_keys({" 卵 ": 2}, "trim");'
        'say map_keys({}, "lower");',
        capsys,
    )

    assert out == (
        'AURORA: {"egg": 2, "milk": 1}\n'
        'AURORA: {"EGG": 2}\n'
        'AURORA: {"卵": 2}\n'
        "AURORA: {}\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'map_keys({"Egg": 1, "egg": 2}, "lower")',
            "新しいキー 'egg' が重なっています",
        ),
        (
            'map_keys({" ": 1}, "trim")',
            "変換すると空になります",
        ),
        (
            'map_keys({"卵": 2}, "text")',
            "map_keys の変換は",
        ),
        ("map_keys([], \"lower\")", "map_keys に渡せるのは辞書だけ"),
    ],
)
def test_map_keys_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


def test_suffix_and_strip_keys(capsys):
    out = _run(
        'say suffix_keys({"卵": 2}, "個");'
        'say suffix_keys({"卵": 2}, "");'
        'say strip_key_prefix({"材料_卵": 2, "牛乳": 1}, "材料_");'
        'say strip_key_prefix({"卵": 2}, "");',
        capsys,
    )

    assert out == (
        'AURORA: {"卵個": 2}\n'
        'AURORA: {"卵": 2}\n'
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        'AURORA: {"卵": 2}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('suffix_keys({"卵": 2}, 1)', "suffix_keys の接尾辞は文字列"),
        (
            'strip_key_prefix({"材料_": 2}, "材料_")',
            "接頭辞だけのキーです",
        ),
        (
            'strip_key_prefix({"材料_卵": 2, "卵": 1}, "材料_")',
            "新しいキー '卵' が重なっています",
        ),
        (
            'strip_key_prefix({"卵": 2}, 1)',
            "strip_key_prefix の接頭辞は文字列",
        ),
    ],
)
def test_suffix_and_strip_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 平ら化の逆向き
def test_unflatten_dict(capsys):
    out = _run(
        'say unflatten_dict({"材料.卵": 2, "材料.牛乳": 1, '
        '"名前": "ケーキ"});'
        'say unflatten_dict({"材料/卵": 2}, "/");'
        "say unflatten_dict({});"
        'say unflatten_dict(flatten_dict({"材料": {"卵": 2}}));',
        capsys,
    )

    assert out == (
        'AURORA: {"材料": {"卵": 2, "牛乳": 1}, '
        '"名前": "ケーキ"}\n'
        'AURORA: {"材料": {"卵": 2}}\n'
        "AURORA: {}\n"
        'AURORA: {"材料": {"卵": 2}}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'unflatten_dict({"材料..卵": 2})',
            "空の部分があります",
        ),
        (
            'unflatten_dict({"材料": 1, "材料.卵": 2})',
            "他のキーと衝突しています",
        ),
        (
            'unflatten_dict({"材料.卵": 2, "材料": 1})',
            "他のキーと衝突しています",
        ),
        (
            'unflatten_dict({"材料": {}, "材料.卵": 2})',
            "他のキーと衝突しています",
        ),
        (
            'unflatten_dict({"卵": 2}, "")',
            "unflatten_dict の区切りは空でない文字列",
        ),
        (
            'unflatten_dict({"卵": 2}, 1)',
            "unflatten_dict の区切りは空でない文字列",
        ),
    ],
)
def test_unflatten_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 集計
def test_value_counts(capsys):
    out = _run(
        'say value_counts({"朝": "卵", "昼": "牛乳", "夜": "卵"});'
        "say value_counts({});",
        capsys,
    )

    assert out == 'AURORA: {"卵": 2, "牛乳": 1}\nAURORA: {}\n'


def test_value_counts_error(capsys):
    with pytest.raises(
        RuntimeError, match="キー '卵' の値は文字列"
    ):
        _run('say value_counts({"卵": 2});', capsys)


def test_median_and_product_values(capsys):
    out = _run(
        'say median_values({"a": 3, "b": 1, "c": 2});'
        'say median_values({"a": 1, "b": 4, "c": 2, "d": 3});'
        'say product_values({"a": 2, "b": 3, "c": 0.5});'
        "say product_values({});",
        capsys,
    )

    assert out == (
        "AURORA: 2\nAURORA: 2.5\nAURORA: 3.0\nAURORA: 1\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("median_values({})", "空の辞書の中央値は求められません"),
        (
            'median_values({"卵": "2"})',
            "キー '卵' の値は有限の数値",
        ),
        (
            'product_values({"済み": true})',
            "キー '済み' の値は有限の数値",
        ),
    ],
)
def test_median_and_product_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 上位・下位の組
def test_top_and_bottom_entries(capsys):
    out = _run(
        'say top_entries({"卵": 2, "牛乳": 5, "粉": 5}, 2);'
        'say bottom_entries({"卵": 2, "牛乳": 5, "粉": 5}, 2);'
        'say top_entries({"卵": 2}, 5);'
        'say top_entries({"卵": 2}, 0);'
        'say bottom_entries({}, 3);'
        'say top_entries({"b": "牛乳", "a": "卵"}, 1);',
        capsys,
    )

    assert out == (
        'AURORA: [{"key": "牛乳", "value": 5}, '
        '{"key": "粉", "value": 5}]\n'
        'AURORA: [{"key": "卵", "value": 2}, '
        '{"key": "牛乳", "value": 5}]\n'
        'AURORA: [{"key": "卵", "value": 2}]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: [{"key": "b", "value": "牛乳"}]\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'top_entries({"卵": 2}, -1)',
            "top_entries の個数は 0 以上",
        ),
        (
            'bottom_entries({"卵": 2}, 1.5)',
            "bottom_entries の個数は整数",
        ),
        (
            'top_entries({"卵": 2, "牛乳": "1"}, 1)',
            "値が数値だけ・文字列だけの辞書です",
        ),
        (
            'top_entries({"卵": true}, 1)',
            "値が数値だけ・文字列だけの辞書です",
        ),
    ],
)
def test_ranked_entries_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 入れ子のパス操作
def test_path_operations(capsys):
    out = _run(
        'add cake = {"材料": {"卵": 2}};'
        'say has_path(cake, ["材料", "卵"]);'
        'say has_path(cake, ["材料", "牛乳"]);'
        'say has_path(cake, ["材料", "卵", "個数"]);'
        'say set_path(cake, ["材料", "牛乳"], 1);'
        'say set_path(cake, ["手順", "焼く"], "30分");'
        'say set_path(cake, ["名前"], "ケーキ");'
        'say remove_path(cake, ["材料", "卵"]);'
        "say cake;",
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        'AURORA: {"材料": {"卵": 2, "牛乳": 1}}\n'
        'AURORA: {"材料": {"卵": 2}, '
        '"手順": {"焼く": "30分"}}\n'
        'AURORA: {"材料": {"卵": 2}, "名前": "ケーキ"}\n'
        'AURORA: {"材料": {}}\n'
        'AURORA: {"材料": {"卵": 2}}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("has_path({}, [])", "has_path のパスは空でない文字列"),
        (
            'has_path({}, ["材料", 1])',
            "has_path のパスの 2 番目は文字列",
        ),
        (
            'set_path({"材料": 1}, ["材料", "卵"], 2)',
            "set_path のキー '材料' の手前は辞書ではありません",
        ),
        (
            'remove_path({"材料": {}}, ["材料", "卵"])',
            "キー '卵' は辞書にありません",
        ),
        (
            'remove_path({"材料": 1}, ["材料", "卵"])',
            "remove_path のキー '卵' の手前は辞書ではありません",
        ),
        (
            'remove_path({}, ["卵"])',
            "キー '卵' は辞書にありません",
        ),
    ],
)
def test_path_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 差分
def test_dict_diff(capsys):
    out = _run(
        'say dict_diff({"卵": 2, "牛乳": 1, "粉": 3}, '
        '{"牛乳": 1, "粉": 4, "砂糖": 1});'
        "say dict_diff({}, {});"
        'say dict_diff({"材料": {"卵": 2}}, '
        '{"材料": {"卵": 2}});',
        capsys,
    )

    assert out == (
        'AURORA: {"added": ["砂糖"], "removed": ["卵"], '
        '"changed": ["粉"]}\n'
        'AURORA: {"added": [], "removed": [], "changed": []}\n'
        'AURORA: {"added": [], "removed": [], "changed": []}\n'
    )


def test_dict_diff_error(capsys):
    with pytest.raises(
        RuntimeError, match="dict_diff に渡せるのは辞書だけ"
    ):
        _run("say dict_diff({}, []);", capsys)


# 📌 同名レシピ優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe map_keys(dict, kind) { serve \"自前\"; }"
        'say map_keys({"Egg": 2}, "lower");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_dict_expansion4(monkeypatch, capsys):
    answers = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(answers)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "map_keys" in out
    assert "dict_diff" in out
