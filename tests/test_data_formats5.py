"""Phase 85 データ形式の拡充 5 のテスト（#85）。

toml_to_json / json_to_toml / format_toml / sort_toml /
query_string_to_json / json_to_query_string /
markdown_table_to_json / json_to_markdown_table /
format_markdown_table / sort_markdown_table /
markdown_table_column / transpose_csv / reverse_csv_rows を、
字句解析から評価・CLI・対話モードまで通して確認する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import run_repl
from asl.evaluator import AslRuntimeError, Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


@pytest.fixture(autouse=True)
def _work_in_tmp(tmp_path, monkeypatch):
    # 🧾 データファイルを置く作業フォルダは一時フォルダにする。
    monkeypatch.chdir(tmp_path)


# 📌 TOML と JSON の変換・整形・並び替え
def test_toml_json_and_format(capsys):
    out = _run(
        "say toml_to_json(\"b = 2\n[a]\nx = 1\n\", 0);"
        ' say json_to_toml(to_json({"b": 2, "a": {"x": 1}}));'
        " say format_toml(\"b=2\na=1\n\");"
        " say sort_toml(\"b = 2\na = 1\n[z]\ny = 2\nx = 1\n\");"
        " say sort_toml(\"items = [{b = 2, a = 1}]\n\");"
        " say format_toml(\"\");",
        capsys,
    )

    assert out == (
        'AURORA: {\n"b": 2,\n"a": {\n"x": 1\n}\n}\n'
        "AURORA: b = 2\n\n[a]\nx = 1\n\n"
        "AURORA: b = 2\na = 1\n\n"
        "AURORA: a = 1\nb = 2\n\n[z]\nx = 1\ny = 2\n\n"
        "AURORA: [[items]]\na = 1\nb = 2\n\n"
        "AURORA: \n"
    )


def test_toml_conversion_errors(capsys):
    with pytest.raises(AslRuntimeError, match="辞書の JSON"):
        _run('say json_to_toml("[1]");', capsys)
    with pytest.raises(AslRuntimeError, match="字下げの幅"):
        _run('say toml_to_json("", 9);', capsys)
    with pytest.raises(AslRuntimeError, match="TOML として読めません"):
        _run('say format_toml("a = \n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say sort_toml(2);", capsys)


# 📌 クエリ文字列と JSON の変換
def test_query_string_json(capsys):
    out = _run(
        'say query_string_to_json("?b=2&a=egg", 0);'
        ' say json_to_query_string(to_json({"a": "egg", "b": 2}));'
        ' say query_string_to_json("", 0);'
        ' say json_to_query_string(to_json({}));',
        capsys,
    )

    assert out == (
        'AURORA: {\n"b": "2",\n"a": "egg"\n}\n'
        "AURORA: a=egg&b=2\n"
        "AURORA: {}\n"
        "AURORA: \n"
    )


def test_query_string_conversion_errors(capsys):
    with pytest.raises(AslRuntimeError, match="辞書の JSON"):
        _run('say json_to_query_string("[1]");', capsys)
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run('say query_string_to_json("a=1&a=2");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列か数値か真偽値"):
        _run(
            'say json_to_query_string(to_json({"a": [1]}));',
            capsys,
        )


# 📌 Markdown 表と JSON の変換・整形・並び替え・列
def test_markdown_table_json_and_format(capsys):
    out = _run(
        "say markdown_table_to_json("
        '"| name | count |\n| --- | --- |\n| egg | 2 |\n", 0);'
        " say json_to_markdown_table(to_json("
        '[{"name": "egg", "count": 2}, {"name": "milk"}]));'
        " say json_to_markdown_table(to_json("
        '[["name"], ["egg"]]));'
        " say json_to_markdown_table(to_json([]));"
        ' say format_markdown_table("name|count\n---|---\negg|2\n");'
        " say sort_markdown_table("
        '"| name |\n| --- |\n| milk |\n| egg |\n", "name");'
        " say markdown_table_column("
        '"| name | count |\n| --- | --- |\n| egg | 2 |\n", 1);',
        capsys,
    )

    assert out == (
        'AURORA: [\n{\n"name": "egg",\n"count": "2"\n}\n]\n'
        "AURORA: | name | count |\n| --- | --- |\n"
        "| egg | 2 |\n| milk |  |\n\n"
        "AURORA: | name |\n| --- |\n| egg |\n\n"
        "AURORA: \n"
        "AURORA: | name | count |\n| --- | --- |\n| egg | 2 |\n\n"
        "AURORA: | name |\n| --- |\n| egg |\n| milk |\n\n"
        'AURORA: ["2"]\n'
    )


def test_markdown_table_conversion_errors(capsys):
    with pytest.raises(AslRuntimeError, match="リストの JSON"):
        _run(
            'say json_to_markdown_table(to_json({"a": 1}));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="辞書だけかリストだけ"):
        _run(
            'say json_to_markdown_table(to_json([{"a": 1}, [1]]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="見出しになるキー"):
        _run(
            "say json_to_markdown_table(to_json([{}]));",
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run(
            "say markdown_table_to_json("
            '"| a | a |\n| --- | --- |\n| 1 | 2 |\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="見出しにありません"):
        _run(
            "say sort_markdown_table("
            '"| a |\n| --- |\n| 1 |\n", "b");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="列の位置"):
        _run(
            "say markdown_table_column("
            '"| a |\n| --- |\n| 1 |\n", 1);',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="列は見出しの名前か"):
        _run(
            "say markdown_table_column("
            '"| a |\n| --- |\n| 1 |\n", true);',
            capsys,
        )


# 📌 CSV の転置と行の逆順
def test_transpose_and_reverse_csv(capsys):
    out = _run(
        'say transpose_csv("name,count\negg,2\nmilk,1\n");'
        ' say reverse_csv_rows("name,count\negg,2\nmilk,1\n");'
        ' say transpose_csv("");'
        ' say reverse_csv_rows("name,count\n");'
        ' say reverse_csv_rows("a;b\n1;2\n3;4\n", ";");'
        ' say transpose_csv("a\tb\n1\t2\n", "tab");',
        capsys,
    )

    assert out == (
        "AURORA: name,egg,milk\ncount,2,1\n\n"
        "AURORA: name,count\nmilk,1\negg,2\n\n"
        "AURORA: \n"
        "AURORA: name,count\n\n"
        "AURORA: a;b\n3;4\n1;2\n\n"
        "AURORA: a\t1\nb\t2\n\n"
    )


def test_csv_transform_errors(capsys):
    with pytest.raises(AslRuntimeError, match="CSV として読めません"):
        _run('say transpose_csv("a,b\n1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="区切り文字"):
        _run('say reverse_csv_rows("a\n1\n", ";;");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say transpose_csv(2);", capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe transpose_csv(text) {\n  serve \"mine\";\n}\n"
        'say transpose_csv("a\n1\n");',
        capsys,
    )

    assert out == "AURORA: mine\n"


def test_repl_can_use_data_formats5(capsys):
    lines = iter(
        [
            'sort_toml("b = 2\na = 1")',
            'transpose_csv("a,b\n1,2")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "toml_to_json" in out
    assert "transpose_csv" in out


def test_cli_e2e_tabulating(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'say sort_toml("b = 2\na = 1\n");\n'
        'say transpose_csv("a,b\n1,2\n");\n',
        encoding="utf-8",
    )
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src")

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        capture_output=True,
        text=True,
        env=env,
        cwd=tmp_path,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout == (
        "AURORA: a = 1\nb = 2\n\n"
        "AURORA: a,1\nb,2\n\n"
    )
