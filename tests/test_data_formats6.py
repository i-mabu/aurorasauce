"""Phase 96 データ形式の拡充 6 のテスト（#96）。

ini_to_toml / toml_to_ini / query_string_to_key_values /
key_values_to_query_string / format_key_values /
format_json_lines / sort_json_lines /
transpose_markdown_table / reverse_markdown_table_rows /
reverse_csv_columns / count_csv_rows /
count_markdown_table_rows / ini_sections を、字句解析から
評価・CLI・対話モードまで通して確認する。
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


# 📌 INI と TOML の変換、セクション名
def test_ini_toml_and_sections(capsys):
    out = _run(
        'say ini_to_toml("[a]\nx=1\n\n[b]\ny=2\n");'
        " say toml_to_ini(\"[a]\nx = 1\n\n[b]\ny = true\n\");"
        ' say ini_sections("[b]\ny=2\n[a]\nx=1\n");'
        ' say ini_to_toml("");'
        ' say toml_to_ini("");'
        ' say ini_sections("");',
        capsys,
    )

    assert out == (
        'AURORA: [a]\nx = "1"\n\n[b]\ny = "2"\n\n'
        "AURORA: [a]\nx=1\n\n[b]\ny=true\n\n"
        'AURORA: ["b", "a"]\n'
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: []\n"
    )


def test_ini_toml_errors(capsys):
    with pytest.raises(AslRuntimeError, match="表（辞書）"):
        _run('say toml_to_ini("x = 1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列か数値か真偽値"):
        _run('say toml_to_ini("[a]\nx = [1]\n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列か数値か真偽値"):
        _run('say toml_to_ini("[a.b]\nx = 1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="parse_ini"):
        _run('say ini_to_toml("x=1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say ini_sections(2);", capsys)


# 📌 クエリ文字列とキーと値の行の変換・整形
def test_query_string_key_values(capsys):
    out = _run(
        'say query_string_to_key_values("?b=2&a=egg+box");'
        ' say key_values_to_query_string("b=2\na=egg box\n");'
        ' say format_key_values("# note\n b = 2 \n\na=egg\n");'
        ' say query_string_to_key_values("");'
        ' say key_values_to_query_string("");'
        ' say format_key_values("");',
        capsys,
    )

    assert out == (
        "AURORA: b=2\na=egg box\n\n"
        "AURORA: b=2&a=egg+box\n"
        "AURORA: b=2\na=egg\n\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
    )


def test_query_string_key_values_errors(capsys):
    with pytest.raises(AslRuntimeError, match="前後に空白"):
        _run(
            'say query_string_to_key_values("a=+egg");', capsys
        )
    with pytest.raises(AslRuntimeError, match="使えません"):
        _run(
            'say query_string_to_key_values("a%20b=1");', capsys
        )
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run('say format_key_values("a=1\na=2\n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say key_values_to_query_string(2);", capsys)


# 📌 JSON Lines の整形と並び替え
def test_format_and_sort_json_lines(capsys):
    out = _run(
        'say format_json_lines("[1,2]\n\n"'
        ' + to_json_lines([{"b": 2}]));'
        ' say sort_json_lines(to_json_lines('
        '[{"b": 2}, [1], {"a": 1}]));'
        ' say format_json_lines("");'
        ' say sort_json_lines("\n");',
        capsys,
    )

    assert out == (
        'AURORA: [1, 2]\n{"b": 2}\n\n'
        'AURORA: [1]\n{"a": 1}\n{"b": 2}\n\n'
        "AURORA: \n"
        "AURORA: \n"
    )


def test_json_lines_errors(capsys):
    with pytest.raises(AslRuntimeError, match="JSON Lines の 2 行目"):
        _run('say format_json_lines("[1]\n[2,\n");', capsys)
    with pytest.raises(AslRuntimeError, match="null"):
        _run('say sort_json_lines("null\n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say format_json_lines(2);", capsys)


# 📌 Markdown 表の転置・行の逆順・行数
def test_markdown_table_transform_and_count(capsys):
    out = _run(
        "say transpose_markdown_table("
        '"| name | count |\n| --- | --- |\n| egg | 2 |\n");'
        " say reverse_markdown_table_rows("
        '"| name |\n| --- |\n| milk |\n| egg |\n");'
        " say count_markdown_table_rows("
        '"| name |\n| --- |\n| milk |\n| egg |\n");'
        " say count_markdown_table_rows("
        '"| name |\n| --- |\n");',
        capsys,
    )

    assert out == (
        "AURORA: | name | egg |\n| --- | --- |\n"
        "| count | 2 |\n\n"
        "AURORA: | name |\n| --- |\n| egg |\n| milk |\n\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
    )


def test_markdown_table_transform_errors(capsys):
    with pytest.raises(
        AslRuntimeError, match="parse_markdown_table"
    ):
        _run('say transpose_markdown_table("| a |\n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say count_markdown_table_rows(2);", capsys)


# 📌 CSV の列の逆順と行数
def test_reverse_csv_columns_and_count(capsys):
    out = _run(
        'say reverse_csv_columns("name,count\negg,2\n");'
        ' say reverse_csv_columns("a;b\n1;2\n", ";");'
        ' say reverse_csv_columns("");'
        ' say count_csv_rows("name,count\negg,2\nmilk,1\n");'
        ' say count_csv_rows("name,count\n");'
        ' say count_csv_rows("");'
        ' say count_csv_rows("a\tb\n1\t2\n", "tab");',
        capsys,
    )

    assert out == (
        "AURORA: count,name\n2,egg\n\n"
        "AURORA: b;a\n2;1\n\n"
        "AURORA: \n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
    )


def test_csv_transform_errors(capsys):
    with pytest.raises(AslRuntimeError, match="CSV として読めません"):
        _run('say count_csv_rows("a,b\n1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="区切り文字"):
        _run('say reverse_csv_columns("a\n1\n", ";;");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say count_csv_rows(2);", capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe count_csv_rows(text) {\n  serve 99;\n}\n"
        'say count_csv_rows("a\n1\n");',
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_repl_can_use_data_formats6(capsys):
    lines = iter(
        [
            'ini_sections("[a]\nx=1")',
            'count_csv_rows("a\n1")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "ini_to_toml" in out
    assert "count_csv_rows" in out


def test_cli_e2e_converting(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'say ini_sections("[a]\nx=1\n");\n'
        'say count_csv_rows("a\n1\n");\n',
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
    assert result.stdout == 'AURORA: ["a"]\nAURORA: 1\n'
