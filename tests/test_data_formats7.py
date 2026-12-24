"""Phase 107 データ形式の拡充 7 のテスト（#107）。

csv_to_json_lines / json_lines_to_csv /
markdown_table_to_json_lines / json_lines_to_markdown_table /
ini_to_csv / csv_to_ini / reverse_json_lines /
reverse_key_values / reverse_query_string / count_json_lines /
count_ini_keys / ini_key_counts / toml_keys を、字句解析から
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


# 📌 CSV と JSON Lines の変換
def test_csv_json_lines(capsys):
    out = _run(
        'say csv_to_json_lines("name,count\negg,3\nmilk,2\n");'
        ' say csv_to_json_lines("name;count\negg;3\n", ";");'
        ' say csv_to_json_lines("");'
        ' say csv_to_json_lines("name,count\n");'
        ' say json_lines_to_csv('
        'to_json_lines([{"name": "egg", "count": 3}]));'
        ' say json_lines_to_csv(to_json_lines([["a", 1], ["b", 2]]));'
        ' say json_lines_to_csv("");',
        capsys,
    )

    assert out == (
        'AURORA: {"name": "egg", "count": "3"}\n'
        '{"name": "milk", "count": "2"}\n\n'
        'AURORA: {"name": "egg", "count": "3"}\n\n'
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: name,count\negg,3\n\n"
        "AURORA: a,1\nb,2\n\n"
        "AURORA: \n"
    )


def test_csv_json_lines_errors(capsys):
    with pytest.raises(AslRuntimeError, match="辞書だけかリストだけ"):
        _run(
            "say json_lines_to_csv("
            "to_json_lines([[1], {\"a\": 1}]));",
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="辞書だけかリストだけ"):
        _run('say json_lines_to_csv("1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="見出し"):
        _run('say csv_to_json_lines("a,a\n1,2\n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say csv_to_json_lines(2);", capsys)
    with pytest.raises(AslRuntimeError, match="区切り文字"):
        _run('say json_lines_to_csv("", ";;");', capsys)


# 📌 Markdown 表と JSON Lines の変換
def test_markdown_json_lines(capsys):
    out = _run(
        'say markdown_table_to_json_lines('
        '"| name | count |\n| --- | --- |\n| egg | 3 |\n");'
        ' say markdown_table_to_json_lines('
        '"| name |\n| --- |\n");'
        ' say json_lines_to_markdown_table('
        'to_json_lines([{"name": "egg", "count": 3}]));'
        ' say json_lines_to_markdown_table('
        'to_json_lines([["name", "count"], ["egg", 3]]));'
        ' say json_lines_to_markdown_table("");',
        capsys,
    )

    assert out == (
        'AURORA: {"name": "egg", "count": "3"}\n\n'
        "AURORA: \n"
        "AURORA: | name | count |\n| --- | --- |\n| egg | 3 |\n\n"
        "AURORA: | name | count |\n| --- | --- |\n| egg | 3 |\n\n"
        "AURORA: \n"
    )


def test_markdown_json_lines_errors(capsys):
    with pytest.raises(AslRuntimeError, match="辞書だけかリストだけ"):
        _run(
            'say json_lines_to_markdown_table('
            'to_json_lines([[1], {"a": 1}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="見出しになるキー"):
        _run(
            "say json_lines_to_markdown_table("
            "to_json_lines([{}]));",
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say markdown_table_to_json_lines(2);", capsys)


# 📌 INI と CSV の変換
def test_ini_csv(capsys):
    out = _run(
        'say ini_to_csv("[pantry]\negg=3\nmilk=2\n\n[fridge]\n");'
        ' say ini_to_csv("");'
        ' say ini_to_csv("[a]\nx=1\n", ";");'
        ' say csv_to_ini("section,key,value\n'
        'pantry,egg,3\nfridge,,\npantry,milk,2\n");'
        ' say csv_to_ini("section,key,value\n");',
        capsys,
    )

    assert out == (
        "AURORA: section,key,value\npantry,egg,3\n"
        "pantry,milk,2\nfridge,,\n\n"
        "AURORA: section,key,value\n\n"
        "AURORA: section;key;value\na;x;1\n\n"
        "AURORA: [pantry]\negg=3\nmilk=2\n\n[fridge]\n\n"
        "AURORA: \n"
    )


def test_ini_csv_errors(capsys):
    with pytest.raises(AslRuntimeError, match="見出しは"):
        _run('say csv_to_ini("name,count\negg,3\n");', capsys)
    with pytest.raises(AslRuntimeError, match="見出しは"):
        _run('say csv_to_ini("");', capsys)
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run(
            'say csv_to_ini("section,key,value\na,x,1\na,x,2\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="値も空"):
        _run(
            'say csv_to_ini("section,key,value\na,,1\n");', capsys
        )
    with pytest.raises(AslRuntimeError, match="前後に空白"):
        _run(
            'say csv_to_ini("section,key,value\na,x, 1\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="使えません"):
        _run(
            'say csv_to_ini("section,key,value\na,b c,1\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="parse_ini"):
        _run('say ini_to_csv("x=1\n");', capsys)


# 📌 順序の逆転
def test_reverse_order(capsys):
    out = _run(
        'say reverse_json_lines('
        'to_json_lines([[1, 2], {"a": 1}, 3]));'
        ' say reverse_json_lines("");'
        ' say reverse_key_values("# note\na=1\nb=2\n");'
        ' say reverse_key_values("");'
        ' say reverse_query_string("?a=1&b=egg+box");'
        ' say reverse_query_string("");',
        capsys,
    )

    assert out == (
        'AURORA: 3\n{"a": 1}\n[1, 2]\n\n'
        "AURORA: \n"
        "AURORA: b=2\na=1\n\n"
        "AURORA: \n"
        "AURORA: b=egg+box&a=1\n"
        "AURORA: \n"
    )


def test_reverse_order_errors(capsys):
    with pytest.raises(AslRuntimeError, match="JSON Lines の 2 行目"):
        _run('say reverse_json_lines("1\n[2,\n");', capsys)
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run('say reverse_key_values("a=1\na=2\n");', capsys)
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run('say reverse_query_string("a=1&a=2");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say reverse_query_string(2);", capsys)


# 📌 件数の集計
def test_counts(capsys):
    out = _run(
        'say count_json_lines("1\n\n2\n");'
        ' say count_json_lines("");'
        ' say count_ini_keys("[a]\nx=1\ny=2\n[b]\n");'
        ' say count_ini_keys("");'
        ' say ini_key_counts("[a]\nx=1\ny=2\n[b]\n");'
        ' say ini_key_counts("");'
        " say toml_keys(\"title = 'memo'\n[pantry]\negg = 3\n\");"
        ' say toml_keys("");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        'AURORA: {"a": 2, "b": 0}\n'
        "AURORA: {}\n"
        'AURORA: ["title", "pantry"]\n'
        "AURORA: []\n"
    )


def test_counts_errors(capsys):
    with pytest.raises(AslRuntimeError, match="null"):
        _run('say count_json_lines("null\n");', capsys)
    with pytest.raises(AslRuntimeError, match="parse_ini"):
        _run('say count_ini_keys("x=1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="TOML"):
        _run('say toml_keys("x = \n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say ini_key_counts(2);", capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe count_json_lines(text) {\n  serve 99;\n}\n"
        'say count_json_lines("1\n");',
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_repl_can_use_data_formats7(capsys):
    lines = iter(
        [
            'count_json_lines("1\n2")',
            'toml_keys("x = 1")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "csv_to_json_lines" in out
    assert "count_json_lines" in out


def test_cli_e2e_registering(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'say count_json_lines("1\n2\n");\n'
        'say reverse_query_string("a=1&b=2");\n',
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
    assert result.stdout == "AURORA: 2\nAURORA: b=2&a=1\n"
