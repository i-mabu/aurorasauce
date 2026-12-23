"""Phase 37 辞書の拡充 2 のテスト（#37）。

map_values / filter_type / keep_value / drop_value /
invert_dict / rename_keys / fill_defaults / get_path /
get_path_or / has_value / keys_with_value / zip_dict /
sort_dict_by_key / sort_dict_by_value を、字句解析から
評価・CLI・対話モードまで通して確認する。
どれも元の辞書を変えない。
"""

import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _error(source: str) -> str:
    with pytest.raises(RuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    return str(caught.value)


# 📌 値の変換（map_values）
def test_map_values_converts_each_value(capsys):
    out = _run(
        'add stock = {"卵": "2", "牛乳": "1.5"};'
        ' say map_values(stock, "number");'
        ' say map_values({"卵": 2, "牛乳": true}, "text");'
        ' say map_values({"a": "egg", "b": "Milk"}, "upper");'
        ' say map_values({"a": "EGG"}, "lower");'
        ' say map_values({"a": " 卵 "}, "trim");'
        " say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 2, "牛乳": 1.5}\n'
        'AURORA: {"卵": "2", "牛乳": "true"}\n'
        'AURORA: {"a": "EGG", "b": "MILK"}\n'
        'AURORA: {"a": "egg"}\n'
        'AURORA: {"a": "卵"}\n'
        'AURORA: {"卵": "2", "牛乳": "1.5"}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say map_values([1], "text");',
            "map_values に渡せるのは辞書だけです",
        ),
        (
            'say map_values({}, "reverse");',
            "map_values の変換は",
        ),
        (
            "say map_values({}, 1);",
            "map_values の変換は",
        ),
        (
            'say map_values({"卵": "たくさん"}, "number");',
            "キー '卵' の値を数値に変換できません",
        ),
        (
            'say map_values({"卵": true}, "number");',
            "キー '卵' の値を数値に変換できません",
        ),
        (
            'say map_values({"卵": 2}, "upper");',
            "キー '卵' の値は文字列で",
        ),
    ],
)
def test_map_values_errors(source, message):
    assert message in _error(source)


# 📌 絞り込み（filter_type / keep_value / drop_value）
def test_filter_type_and_value(capsys):
    out = _run(
        'add stock = {"卵": 2, "メモ": "要確認", "牛乳": 1,'
        ' "済み": true, "材料": [1], "内訳": {}};'
        ' say filter_type(stock, "数値");'
        ' say filter_type(stock, "文字列");'
        ' say filter_type(stock, "真偽値");'
        ' say filter_type(stock, "リスト");'
        ' say filter_type(stock, "辞書");'
        " say keep_value(stock, 2);"
        " say drop_value(stock, 2);"
        " say keep_value({\"卵\": 1}, true);"
        " say count(stock);",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        'AURORA: {"メモ": "要確認"}\n'
        'AURORA: {"済み": true}\n'
        'AURORA: {"材料": [1]}\n'
        'AURORA: {"内訳": {}}\n'
        'AURORA: {"卵": 2}\n'
        'AURORA: {"メモ": "要確認", "牛乳": 1, "済み": true,'
        ' "材料": [1], "内訳": {}}\n'
        "AURORA: {}\n"
        "AURORA: 6\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say filter_type([], "数値");',
            "filter_type に渡せるのは辞書だけです",
        ),
        (
            'say filter_type({}, "number");',
            "filter_type の型は",
        ),
        (
            "say keep_value([], 1);",
            "keep_value に渡せるのは辞書だけです",
        ),
        (
            "say drop_value([], 1);",
            "drop_value に渡せるのは辞書だけです",
        ),
    ],
)
def test_filter_errors(source, message):
    assert message in _error(source)


# 📌 反転（invert_dict）
def test_invert_dict(capsys):
    out = _run(
        'add labels = {"卵": "egg", "牛乳": "milk"};'
        " say invert_dict(labels);"
        " say invert_dict({});"
        " say labels;",
        capsys,
    )

    assert out == (
        'AURORA: {"egg": "卵", "milk": "牛乳"}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": "egg", "牛乳": "milk"}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say invert_dict([]);",
            "invert_dict に渡せるのは辞書だけです",
        ),
        (
            'say invert_dict({"卵": 2});',
            "キー '卵' の値は文字列で",
        ),
        (
            'say invert_dict({"卵": "egg", "うずら": "egg"});',
            "値 'egg' が重なっています",
        ),
    ],
)
def test_invert_dict_errors(source, message):
    assert message in _error(source)


# 📌 改名と既定値埋め（rename_keys / fill_defaults）
def test_rename_keys_and_fill_defaults(capsys):
    out = _run(
        'add stock = {"卵": 2, "牛乳": 1};'
        ' say rename_keys(stock, {"卵": "たまご"});'
        " say rename_keys(stock, {});"
        ' say fill_defaults(stock, {"卵": 0, "砂糖": 1});'
        ' say fill_defaults({}, {"砂糖": 1});'
        " say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"たまご": 2, "牛乳": 1}\n'
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        'AURORA: {"卵": 2, "牛乳": 1, "砂糖": 1}\n'
        'AURORA: {"砂糖": 1}\n'
        'AURORA: {"卵": 2, "牛乳": 1}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say rename_keys([], {"卵": "たまご"});',
            "rename_keys に渡せるのは辞書だけです",
        ),
        (
            'say rename_keys({"卵": 2}, []);',
            "rename_keys に渡せるのは辞書だけです",
        ),
        (
            'say rename_keys({"卵": 2}, {"砂糖": "さとう"});',
            "キー '砂糖' は辞書にありません",
        ),
        (
            'say rename_keys({"卵": 2}, {"卵": 3});',
            "新しい名前は文字列で",
        ),
        (
            'say rename_keys({"卵": 2, "牛乳": 1},'
            ' {"卵": "牛乳"});',
            "新しいキー '牛乳' が重なっています",
        ),
        (
            'say rename_keys({"卵": 2, "牛乳": 1},'
            ' {"卵": "材料", "牛乳": "材料"});',
            "新しいキー '材料' が重なっています",
        ),
        (
            "say fill_defaults([], {});",
            "fill_defaults に渡せるのは辞書だけです",
        ),
        (
            "say fill_defaults({}, []);",
            "fill_defaults に渡せるのは辞書だけです",
        ),
    ],
)
def test_rename_and_defaults_errors(source, message):
    assert message in _error(source)


# 📌 入れ子の取得（get_path / get_path_or）
def test_get_path_and_default(capsys):
    out = _run(
        'add dish = {"材料": {"卵": 2, "牛乳": false}};'
        ' say get_path(dish, ["材料", "卵"]);'
        ' say get_path(dish, ["材料"]);'
        ' say get_path_or(dish, ["材料", "牛乳"], true);'
        ' say get_path_or(dish, ["材料", "砂糖"], 0);'
        ' say get_path_or(dish, ["材料", "卵", "個数"], 0);'
        ' say get_path_or({}, ["材料"], "なし");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        'AURORA: {"卵": 2, "牛乳": false}\n'
        "AURORA: false\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: なし\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say get_path([], ["卵"]);',
            "get_path に渡せるのは辞書だけです",
        ),
        (
            'say get_path_or([], ["卵"], 0);',
            "get_path_or に渡せるのは辞書だけです",
        ),
        (
            "say get_path({}, []);",
            "パスは空でない文字列のリストで",
        ),
        (
            'say get_path({}, "卵");',
            "パスは空でない文字列のリストで",
        ),
        (
            'say get_path_or({}, ["材料", 1], 0);',
            "パスの 2 番目は文字列で",
        ),
        (
            'say get_path({"材料": {}}, ["材料", "卵"]);',
            "キー '卵' は辞書にありません",
        ),
        (
            'say get_path({"材料": 2}, ["材料", "卵"]);',
            "キー '卵' の手前は辞書ではありません",
        ),
    ],
)
def test_get_path_errors(source, message):
    assert message in _error(source)


# 📌 値による検索（has_value / keys_with_value）
def test_has_value_and_keys_with_value(capsys):
    out = _run(
        'add stock = {"卵": 2, "牛乳": 1, "小麦粉": 2.0,'
        ' "済み": true};'
        " say has_value(stock, 2);"
        " say has_value(stock, 3);"
        " say has_value(stock, true);"
        " say keys_with_value(stock, 2);"
        " say keys_with_value(stock, 3);"
        ' say keys_with_value({"材料": [1, 2]}, [1, 2]);',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        'AURORA: ["卵", "小麦粉"]\n'
        "AURORA: []\n"
        'AURORA: ["材料"]\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say has_value([], 1);",
            "has_value に渡せるのは辞書だけです",
        ),
        (
            "say keys_with_value([], 1);",
            "keys_with_value に渡せるのは辞書だけです",
        ),
    ],
)
def test_value_search_errors(source, message):
    assert message in _error(source)


# 📌 キーと値のリストからの作成（zip_dict）
def test_zip_dict(capsys):
    out = _run(
        'say zip_dict(["卵", "牛乳"], [2, 1]);'
        " say zip_dict([], []);",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        "AURORA: {}\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say zip_dict("卵", [2]);',
            "キーは文字列のリストで",
        ),
        (
            'say zip_dict(["卵"], "2");',
            "zip_dict に渡せるのはリストだけです",
        ),
        (
            "say zip_dict([1], [2]);",
            "キーの 1 番目は文字列で",
        ),
        (
            'say zip_dict(["卵", "牛乳"], [2]);',
            "キーと値は同じ長さで",
        ),
        (
            'say zip_dict(["卵", "卵"], [2, 3]);',
            "キー '卵' が重なっています",
        ),
    ],
)
def test_zip_dict_errors(source, message):
    assert message in _error(source)


# 📌 並び替え（sort_dict_by_key / sort_dict_by_value）
def test_sort_dict_by_key_and_value(capsys):
    out = _run(
        'add stock = {"牛乳": 1, "卵": 2, "小麦粉": 2};'
        " say sort_dict_by_key(stock);"
        ' say sort_dict_by_key(stock, "desc");'
        " say sort_dict_by_value(stock);"
        ' say sort_dict_by_value(stock, "desc");'
        ' say sort_dict_by_value({"b": "牛乳", "a": "卵"});'
        " say sort_dict_by_value({});"
        " say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 2, "小麦粉": 2, "牛乳": 1}\n'
        'AURORA: {"牛乳": 1, "小麦粉": 2, "卵": 2}\n'
        'AURORA: {"牛乳": 1, "卵": 2, "小麦粉": 2}\n'
        'AURORA: {"卵": 2, "小麦粉": 2, "牛乳": 1}\n'
        'AURORA: {"a": "卵", "b": "牛乳"}\n'
        "AURORA: {}\n"
        'AURORA: {"牛乳": 1, "卵": 2, "小麦粉": 2}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say sort_dict_by_key([]);",
            "sort_dict_by_key に渡せるのは辞書だけです",
        ),
        (
            "say sort_dict_by_value([]);",
            "sort_dict_by_value に渡せるのは辞書だけです",
        ),
        (
            'say sort_dict_by_key({}, "up");',
            "向きは \"asc\" か \"desc\" で",
        ),
        (
            "say sort_dict_by_value({}, 1);",
            "向きは \"asc\" か \"desc\" で",
        ),
        (
            'say sort_dict_by_value({"卵": 2, "メモ": "要確認"});',
            "値が数値だけ・文字列だけの辞書です",
        ),
        (
            'say sort_dict_by_value({"卵": 2, "済み": true});',
            "値が数値だけ・文字列だけの辞書です",
        ),
        (
            'say sort_dict_by_value({"材料": [1]});',
            "値が数値だけ・文字列だけの辞書です",
        ),
    ],
)
def test_sort_dict_errors(source, message):
    assert message in _error(source)


# 📌 引数の個数と try / rescue
@pytest.mark.parametrize(
    "source",
    [
        "say map_values({});",
        'say filter_type({}, "数値", []);',
        "say keep_value({});",
        "say drop_value({}, 1, 2);",
        "say invert_dict();",
        "say rename_keys({});",
        "say fill_defaults({}, {}, {});",
        "say get_path({});",
        'say get_path_or({}, ["卵"]);',
        "say has_value({});",
        "say keys_with_value({}, 1, 2);",
        "say zip_dict([]);",
        'say sort_dict_by_key({}, "asc", "desc");',
        "say sort_dict_by_value({}, \"asc\", \"desc\");",
    ],
)
def test_arity_errors(source):
    assert _error(source).startswith("line 1: ")


def test_errors_can_be_rescued(capsys):
    out = _run(
        'try { say invert_dict({"卵": "egg", "うずら": "egg"}); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert out == (
        "AURORA: line 1: invert_dict の値 'egg' が"
        "重なっています\n"
    )


def test_error_line_number():
    message = _error(
        'add stock = {"卵": 2};\nsay get_path(stock, ["砂糖"]);'
    )

    assert message.startswith("line 2: ")


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe map_values(d, op) { serve "自前"; }'
        ' recipe invert_dict(d) { serve "自前"; }'
        ' recipe get_path_or(d, path, fallback) { serve "自前"; }'
        ' recipe zip_dict(ks, vs) { serve "自前"; }'
        ' recipe sort_dict_by_value(d) { serve "自前"; }'
        ' say map_values({}, "text");'
        " say invert_dict({});"
        ' say get_path_or({}, ["卵"], 0);'
        " say zip_dict([], []);"
        " say sort_dict_by_value({});",
        capsys,
    )

    assert out == "AURORA: 自前\n" * 5


# 📌 CLI と対話モード
def test_cli_runs_stockroom_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "stockroom.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 反転できません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_dict_expansion2(capsys):
    lines = iter(
        [
            ":help",
            'invert_dict({"卵": "egg"})',
            'get_path_or({}, ["材料", "卵"], 0)',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "map_values" in out
    assert "sort_dict_by_value" in out
    assert out.endswith('{"egg": "卵"}\n0\n')
