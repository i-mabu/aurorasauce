"""Phase 103 辞書の拡充 8 のテスト（#103）。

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


def _run_repl(source: str, capsys) -> str:
    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 キーの接頭辞・接尾辞・部分一致での検索
def test_keys_starting_ending_containing(capsys):
    out = _run(
        'say keys_starting_with({"apple": 3, "apricot": 5,'
        ' "banana": 2}, "ap");'
        'say keys_ending_with({"apple": 3, "apricot": 5,'
        ' "banana": 2}, "a");'
        'say keys_containing({"apple": 3, "apricot": 5,'
        ' "banana": 2}, "pri");'
        'say keys_starting_with({"a": 1, "b": 2}, "");'
        'say keys_ending_with({"a": 1, "b": 2}, "");'
        'say keys_containing({"a": 1, "b": 2}, "");'
        'say keys_starting_with({}, "a");'
        'say keys_containing({"apple": 3}, "z");',
        capsys,
    )

    assert out == (
        'AURORA: ["apple", "apricot"]\n'
        'AURORA: ["banana"]\n'
        'AURORA: ["apricot"]\n'
        'AURORA: ["a", "b"]\n'
        'AURORA: ["a", "b"]\n'
        'AURORA: ["a", "b"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 1 キーの改名と、無いキーへの追加
def test_rename_key_and_put_if_absent(capsys):
    out = _run(
        'say rename_key({"apple": 3, "banana": 2, "cherry": 1},'
        ' "banana", "berry");'
        'say rename_key({"apple": 3}, "apple", "apple");'
        'say put_if_absent({"apple": 3}, "banana", 2);'
        'say put_if_absent({"apple": 3}, "apple", 9);'
        'say put_if_absent({}, "apple", [1]);'
        "add stock = {\"apple\": 3};"
        'say rename_key(stock, "apple", "berry");'
        'say put_if_absent(stock, "banana", 2);'
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"apple": 3, "berry": 2, "cherry": 1}\n'
        'AURORA: {"apple": 3}\n'
        'AURORA: {"apple": 3, "banana": 2}\n'
        'AURORA: {"apple": 3}\n'
        'AURORA: {"apple": [1]}\n'
        'AURORA: {"berry": 3}\n'
        'AURORA: {"apple": 3, "banana": 2}\n'
        'AURORA: {"apple": 3}\n'
    )


# 📌 値の置き換えと、型の除外
def test_replace_dict_value_and_drop_type(capsys):
    out = _run(
        'say replace_dict_value({"a": 3, "b": 3, "c": 1}, 3, 0);'
        'say replace_dict_value({"a": 1, "b": true}, true, 9);'
        'say replace_dict_value({"a": 1, "b": 1.0}, 1, 9);'
        'say replace_dict_value({"a": [1], "b": [2]}, [1], [9]);'
        'say replace_dict_value({"a": 1}, 2, 9);'
        'say drop_type({"a": 3, "note": "fresh", "b": 2},'
        ' "文字列");'
        'say drop_type({"a": 3, "b": true, "c": [1]}, "数値");'
        'say drop_type({"a": {"x": 1}, "b": 2}, "辞書");'
        'say drop_type({}, "真偽値");',
        capsys,
    )

    assert out == (
        'AURORA: {"a": 0, "b": 0, "c": 1}\n'
        'AURORA: {"a": 1, "b": 9}\n'
        'AURORA: {"a": 9, "b": 9}\n'
        'AURORA: {"a": [9], "b": [2]}\n'
        'AURORA: {"a": 1}\n'
        'AURORA: {"a": 3, "b": 2}\n'
        'AURORA: {"b": true, "c": [1]}\n'
        'AURORA: {"b": 2}\n'
        "AURORA: {}\n"
    )


# 📌 値の長さでの並び替え
def test_sort_dict_by_value_length(capsys):
    out = _run(
        'say sort_dict_by_value_length({"a": "xyz", "b": [1],'
        ' "c": "de"});'
        'say sort_dict_by_value_length({"a": "xyz", "b": [1],'
        ' "c": "de"}, "desc");'
        'say sort_dict_by_value_length({"a": "xy", "b": [1, 2],'
        ' "c": "z"}, "asc");'
        'say sort_dict_by_value_length({"a": {"x": 1, "y": 2},'
        ' "b": "z"});'
        "say sort_dict_by_value_length({});",
        capsys,
    )

    assert out == (
        'AURORA: {"b": [1], "c": "de", "a": "xyz"}\n'
        'AURORA: {"a": "xyz", "c": "de", "b": [1]}\n'
        'AURORA: {"c": "z", "a": "xy", "b": [1, 2]}\n'
        'AURORA: {"b": "z", "a": {"x": 1, "y": 2}}\n'
        "AURORA: {}\n"
    )


# 📌 キー長の件数と、最長・最短のキー
def test_key_length_counts_and_extreme_keys(capsys):
    out = _run(
        'say key_length_counts({"a": 1, "bb": 2, "ccc": 3,'
        ' "dd": 4});'
        'say key_length_counts({"ccc": 3, "a": 1});'
        "say key_length_counts({});"
        'say longest_key({"a": 1, "bb": 2, "ccc": 3, "ddd": 4});'
        'say shortest_key({"bb": 2, "a": 1, "c": 3});'
        'say longest_key({"only": 1});'
        'say shortest_key({"only": 1});',
        capsys,
    )

    assert out == (
        'AURORA: {"1": 1, "2": 2, "3": 1}\n'
        'AURORA: {"1": 1, "3": 1}\n'
        "AURORA: {}\n"
        "AURORA: ccc\n"
        "AURORA: a\n"
        "AURORA: only\n"
        "AURORA: only\n"
    )


# 📌 二乗和と二乗平均平方根
def test_sum_squares_and_root_mean_square_values(capsys):
    out = _run(
        'say sum_squares_values({"a": 3, "b": 4});'
        'say sum_squares_values({"a": -3, "b": 0});'
        "say sum_squares_values({});"
        'say sum_squares_values({"a": 1.5, "b": 2});'
        'say root_mean_square_values({"a": 3, "b": 4});'
        'say root_mean_square_values({"a": -5});'
        'say root_mean_square_values({"a": 0, "b": 0});'
        'say root_mean_square_values({"a": 2, "b": 2});',
        capsys,
    )

    assert out == (
        "AURORA: 25\n"
        "AURORA: 9\n"
        "AURORA: 0\n"
        "AURORA: 6.25\n"
        "AURORA: 3.5355339059327378\n"
        "AURORA: 5.0\n"
        "AURORA: 0.0\n"
        "AURORA: 2.0\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        'recipe longest_key(dict) { serve "自前"; }'
        'say longest_key({"a": 1});',
        capsys,
    )

    assert out == "AURORA: 自前\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("keys_starting_with(1, \"a\")", "keys_starting_with に渡せるのは"),
        ("keys_starting_with({}, 1)", "keys_starting_with の接頭辞は"),
        ("keys_ending_with(1, \"a\")", "keys_ending_with に渡せるのは"),
        ("keys_ending_with({}, 1)", "keys_ending_with の接尾辞は"),
        ("keys_containing(1, \"a\")", "keys_containing に渡せるのは"),
        ("keys_containing({}, 1)", "keys_containing の部分は"),
        ("rename_key(1, \"a\", \"b\")", "rename_key に渡せるのは"),
        ("rename_key({}, 1, \"b\")", "rename_key のキーは"),
        ("rename_key({\"a\": 1}, \"a\", 2)", "rename_key の新しい名前は"),
        (
            "rename_key({\"a\": 1}, \"b\", \"c\")",
            "キー 'b' は辞書にありません",
        ),
        (
            "rename_key({\"a\": 1, \"b\": 2}, \"a\", \"b\")",
            "rename_key の新しいキー 'b' が重なっています",
        ),
        ("put_if_absent(1, \"a\", 2)", "put_if_absent に渡せるのは"),
        ("put_if_absent({}, 1, 2)", "put_if_absent のキーは"),
        ("replace_dict_value(1, 2, 3)", "replace_dict_value に渡せるのは"),
        ("drop_type(1, \"数値\")", "drop_type に渡せるのは"),
        ("drop_type({}, \"整数\")", "drop_type の型は"),
        (
            "sort_dict_by_value_length(1)",
            "sort_dict_by_value_length に渡せるのは",
        ),
        (
            "sort_dict_by_value_length({\"a\": 1})",
            "sort_dict_by_value_length のキー 'a' の値は",
        ),
        (
            "sort_dict_by_value_length({\"a\": true})",
            "sort_dict_by_value_length のキー 'a' の値は",
        ),
        (
            "sort_dict_by_value_length({}, \"up\")",
            "sort_dict_by_value_length の向きは",
        ),
        ("key_length_counts(1)", "key_length_counts に渡せるのは"),
        ("longest_key(1)", "longest_key に渡せるのは"),
        ("longest_key({})", "空の辞書のlongest_keyは"),
        ("shortest_key(1)", "shortest_key に渡せるのは"),
        ("shortest_key({})", "空の辞書のshortest_keyは"),
        ("sum_squares_values(1)", "sum_squares_values に渡せるのは"),
        (
            "sum_squares_values({\"a\": \"x\"})",
            "sum_squares_values のキー 'a' の値は有限の数値",
        ),
        (
            "sum_squares_values({\"a\": true})",
            "sum_squares_values のキー 'a' の値は有限の数値",
        ),
        (
            "root_mean_square_values(1)",
            "root_mean_square_values に渡せるのは",
        ),
        (
            "root_mean_square_values({})",
            "空の辞書のroot_mean_square_valuesは",
        ),
        (
            "root_mean_square_values({\"a\": \"x\"})",
            "root_mean_square_values のキー 'a' の値は有限の数値",
        ),
    ],
)
def test_dict_expansion8_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_dict_expansion8_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say longest_key({}, {});", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say rename_key({"a": 1}, "a");', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say sort_dict_by_value_length({}, "asc", 1);', capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_dict_expansion8(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "keys_starting_with" in out
    assert "root_mean_square_values" in out
