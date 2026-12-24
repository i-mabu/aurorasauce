"""Phase 118 データ形式の拡充 8 のテスト（#118）。

key_values_to_csv / csv_to_key_values / query_string_to_csv /
csv_to_query_string / ini_to_json_lines / json_lines_to_ini /
json_lines_keys / markdown_table_header / count_csv_columns /
count_markdown_table_columns / count_ini_sections /
count_toml_keys / toml_sections を、字句解析から評価・CLI・
対話モードまで通して確認する。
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


# 📌 キーと値の行・クエリ文字列と CSV の変換
def test_key_values_query_csv(capsys):
    out = _run(
        'say key_values_to_csv("egg=3\nmilk=2\n");'
        ' say key_values_to_csv("");'
        ' say key_values_to_csv("egg=3\n", ";");'
        ' say csv_to_key_values("key,value\negg,3\n");'
        ' say csv_to_key_values("key,value\n");'
        ' say query_string_to_csv("egg=3&note=egg+box");'
        ' say query_string_to_csv("");'
        ' say csv_to_query_string('
        '"key,value\negg,3\nnote,egg box\n");'
        ' say csv_to_query_string("key,value\n");',
        capsys,
    )

    assert out == (
        "AURORA: key,value\negg,3\nmilk,2\n\n"
        "AURORA: key,value\n\n"
        "AURORA: key;value\negg;3\n\n"
        "AURORA: egg=3\n\n"
        "AURORA: \n"
        "AURORA: key,value\negg,3\nnote,egg box\n\n"
        "AURORA: key,value\n\n"
        "AURORA: egg=3&note=egg+box\n"
        "AURORA: \n"
    )


def test_key_values_query_csv_errors(capsys):
    with pytest.raises(AslRuntimeError, match="見出し"):
        _run('say csv_to_key_values("name,count\negg,3\n");', capsys)
    with pytest.raises(AslRuntimeError, match="見出し"):
        _run('say csv_to_query_string("");', capsys)
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run(
            'say csv_to_key_values("key,value\na,1\na,2\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="使えません"):
        _run(
            'say csv_to_key_values("key,value\na b,1\n");', capsys
        )
    with pytest.raises(AslRuntimeError, match="前後に空白"):
        _run(
            'say csv_to_key_values("key,value\na, 1\n");', capsys
        )
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run(
            'say csv_to_query_string("key,value\na,1\na,2\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="空"):
        _run('say csv_to_query_string("key,value\n,1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say key_values_to_csv(2);", capsys)
    with pytest.raises(AslRuntimeError, match="区切り文字"):
        _run('say query_string_to_csv("", ";;");', capsys)


# 📌 INI と JSON Lines の変換
def test_ini_json_lines(capsys):
    out = _run(
        'say ini_to_json_lines("[pantry]\negg=3\n\n[fridge]\n");'
        ' say ini_to_json_lines("");'
        ' say json_lines_to_ini(ini_to_json_lines('
        '"[pantry]\negg=3\n\n[fridge]\n"));'
        ' say json_lines_to_ini("");',
        capsys,
    )

    assert out == (
        'AURORA: {"section": "pantry", "key": "egg", '
        '"value": "3"}\n'
        '{"section": "fridge", "key": "", "value": ""}\n\n'
        "AURORA: \n"
        "AURORA: [pantry]\negg=3\n\n[fridge]\n\n"
        "AURORA: \n"
    )


def test_ini_json_lines_errors(capsys):
    with pytest.raises(AslRuntimeError, match="辞書で書いて"):
        _run("say json_lines_to_ini(to_json_lines(["
             '{"section": "a"}]));', capsys)
    with pytest.raises(AslRuntimeError, match="文字列で書いて"):
        _run(
            "say json_lines_to_ini(to_json_lines(["
            '{"section": "a", "key": "b", "value": 1}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="使えません"):
        _run(
            "say json_lines_to_ini(to_json_lines(["
            '{"section": "[a]", "key": "b", "value": "1"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="値も空"):
        _run(
            "say json_lines_to_ini(to_json_lines(["
            '{"section": "a", "key": "", "value": "1"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run(
            "say json_lines_to_ini(to_json_lines(["
            '{"section": "a", "key": "b", "value": "1"}, '
            '{"section": "a", "key": "b", "value": "2"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="前後に空白"):
        _run(
            "say json_lines_to_ini(to_json_lines(["
            '{"section": "a", "key": "b", "value": " 1"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="parse_ini"):
        _run('say ini_to_json_lines("x=1\n");', capsys)


# 📌 キーと見出しの取り出し、件数の集計
def test_extract_and_counts(capsys):
    out = _run(
        "say json_lines_keys(to_json_lines(["
        '{"name": "egg"}, {"name": "milk", "count": 2}]));'
        ' say json_lines_keys("");'
        ' say markdown_table_header('
        '"| name | count |\n| --- | --- |\n| egg | 3 |\n");'
        ' say count_csv_columns("name,count\negg,3\n");'
        ' say count_csv_columns("");'
        ' say count_csv_columns("name;count\negg;3\n", ";");'
        ' say count_markdown_table_columns('
        '"| name | count |\n| --- | --- |\n");'
        ' say count_ini_sections("[a]\nx=1\n\n[b]\n");'
        ' say count_ini_sections("");'
        " say count_toml_keys("
        '"title = \'memo\'\n[pantry]\negg = 3\n");'
        ' say count_toml_keys("");'
        " say toml_sections("
        '"title = \'memo\'\n[pantry]\negg = 3\n[fridge]\n");'
        ' say toml_sections("");',
        capsys,
    )

    assert out == (
        'AURORA: ["name", "count"]\n'
        "AURORA: []\n"
        'AURORA: ["name", "count"]\n'
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        'AURORA: ["pantry", "fridge"]\n'
        "AURORA: []\n"
    )


def test_extract_and_counts_errors(capsys):
    with pytest.raises(AslRuntimeError, match="辞書で書いて"):
        _run('say json_lines_keys("[1]\n");', capsys)
    with pytest.raises(AslRuntimeError, match="parse_markdown_table"):
        _run('say markdown_table_header("name\n");', capsys)
    with pytest.raises(AslRuntimeError, match="CSV"):
        _run('say count_csv_columns("a,b\n1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="parse_ini"):
        _run('say count_ini_sections("x=1\n");', capsys)
    with pytest.raises(AslRuntimeError, match="TOML"):
        _run('say toml_sections("x = \n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say count_toml_keys(2);", capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe count_csv_columns(text) {\n  serve 99;\n}\n"
        'say count_csv_columns("a,b\n");',
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_repl_can_use_data_formats8(capsys):
    lines = iter(
        [
            'count_csv_columns("a,b")',
            'toml_sections("[pantry]")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "key_values_to_csv" in out
    assert "count_csv_columns" in out


def test_cli_e2e_cataloguing(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'say csv_to_query_string("key,value\na,1\n");\n'
        'say count_ini_sections("[a]\n");\n',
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
    assert result.stdout == "AURORA: a=1\nAURORA: 1\n"
