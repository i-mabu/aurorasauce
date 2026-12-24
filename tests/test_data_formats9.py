"""Phase 129 データ形式の拡充 9 のテスト（#129）。

key_values_to_json_lines / json_lines_to_key_values /
query_string_to_json_lines / json_lines_to_query_string /
toml_to_csv / csv_to_toml / query_string_keys /
key_values_keys / toml_section_keys / json_lines_values /
count_query_string_pairs / count_key_values /
count_toml_sections を、字句解析から評価・CLI・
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


# 📌 キーと値の行・クエリ文字列と JSON Lines の変換
def test_pairs_json_lines(capsys):
    out = _run(
        'say key_values_to_json_lines("egg=3\nmilk=2\n");'
        ' say key_values_to_json_lines("");'
        " say json_lines_to_key_values("
        'key_values_to_json_lines("egg=3\nmilk=2\n"));'
        ' say json_lines_to_key_values("");'
        ' say query_string_to_json_lines("egg=3&note=egg+box");'
        ' say query_string_to_json_lines("");'
        " say json_lines_to_query_string("
        'query_string_to_json_lines("egg=3&note=egg+box"));'
        ' say json_lines_to_query_string("");',
        capsys,
    )

    assert out == (
        'AURORA: {"key": "egg", "value": "3"}\n'
        '{"key": "milk", "value": "2"}\n\n'
        "AURORA: \n"
        "AURORA: egg=3\nmilk=2\n\n"
        "AURORA: \n"
        'AURORA: {"key": "egg", "value": "3"}\n'
        '{"key": "note", "value": "egg box"}\n\n'
        "AURORA: \n"
        "AURORA: egg=3&note=egg+box\n"
        "AURORA: \n"
    )


def test_pairs_json_lines_errors(capsys):
    with pytest.raises(AslRuntimeError, match="辞書で書いて"):
        _run(
            'say json_lines_to_key_values(to_json_lines([{"key": "a"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="文字列で書いて"):
        _run(
            "say json_lines_to_query_string(to_json_lines(["
            '{"key": "a", "value": 1}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="使えません"):
        _run(
            "say json_lines_to_key_values(to_json_lines(["
            '{"key": "a b", "value": "1"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="前後に空白"):
        _run(
            "say json_lines_to_key_values(to_json_lines(["
            '{"key": "a", "value": " 1"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run(
            "say json_lines_to_query_string(to_json_lines(["
            '{"key": "a", "value": "1"}, '
            '{"key": "a", "value": "2"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="空"):
        _run(
            "say json_lines_to_query_string(to_json_lines(["
            '{"key": "", "value": "1"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="parse_key_values"):
        _run('say key_values_to_json_lines("egg\n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say query_string_to_json_lines(2);", capsys)


# 📌 TOML と CSV の変換
def test_toml_csv(capsys):
    out = _run(
        "say toml_to_csv("
        '"[pantry]\negg = 3\nopen = true\n\n[fridge]\n");'
        ' say toml_to_csv("");'
        ' say toml_to_csv("[pantry]\negg = 3\n", ";");'
        " say csv_to_toml(toml_to_csv("
        '"[pantry]\negg = 3\n\n[fridge]\n"));'
        ' say csv_to_toml("section,key,value\n");',
        capsys,
    )

    assert out == (
        "AURORA: section,key,value\n"
        "pantry,egg,3\npantry,open,true\nfridge,,\n\n"
        "AURORA: section,key,value\n\n"
        "AURORA: section;key;value\npantry;egg;3\n\n"
        'AURORA: [pantry]\negg = "3"\n\n[fridge]\n\n'
        "AURORA: \n"
    )


def test_toml_csv_errors(capsys):
    with pytest.raises(AslRuntimeError, match="表"):
        _run("say toml_to_csv(\"title = 'memo'\n\");", capsys)
    with pytest.raises(AslRuntimeError, match="文字列か数値か真偽値"):
        _run('say toml_to_csv("[pantry]\negg = [3]\n");', capsys)
    with pytest.raises(AslRuntimeError, match="見出し"):
        _run('say csv_to_toml("name,count\negg,3\n");', capsys)
    with pytest.raises(AslRuntimeError, match="見出し"):
        _run('say csv_to_toml("");', capsys)
    with pytest.raises(AslRuntimeError, match="使えません"):
        _run(
            'say csv_to_toml("section,key,value\n[a],egg,3\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="値も空"):
        _run(
            'say csv_to_toml("section,key,value\npantry,,3\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="重なっています"):
        _run(
            'say csv_to_toml("section,key,value\npantry,egg,3\npantry,egg,2\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="区切り文字"):
        _run('say toml_to_csv("", ";;");', capsys)


# 📌 キーと値の取り出し、件数の集計
def test_extract_and_counts(capsys):
    out = _run(
        'say query_string_keys("egg=3&milk=2");'
        ' say query_string_keys("");'
        ' say key_values_keys("egg=3\nmilk=2\n");'
        ' say key_values_keys("");'
        " say toml_section_keys("
        '"[pantry]\negg = 3\nmilk = 2\n", "pantry");'
        ' say toml_section_keys("[fridge]\n", "fridge");'
        " say json_lines_values(to_json_lines(["
        '{"name": "egg"}, {"name": "milk", "count": 2}]), '
        '"name");'
        ' say json_lines_values("", "name");'
        ' say count_query_string_pairs("egg=3&milk=2");'
        ' say count_query_string_pairs("");'
        ' say count_key_values("egg=3\nmilk=2\n");'
        ' say count_key_values("");'
        " say count_toml_sections("
        "\"title = 'memo'\n[pantry]\negg = 3\n[fridge]\n\");"
        ' say count_toml_sections("");',
        capsys,
    )

    assert out == (
        'AURORA: ["egg", "milk"]\n'
        "AURORA: []\n"
        'AURORA: ["egg", "milk"]\n'
        "AURORA: []\n"
        'AURORA: ["egg", "milk"]\n'
        "AURORA: []\n"
        'AURORA: ["egg", "milk"]\n'
        "AURORA: []\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
    )


def test_extract_and_counts_errors(capsys):
    with pytest.raises(AslRuntimeError, match="表 .* はありません"):
        _run('say toml_section_keys("[pantry]\n", "fridge");', capsys)
    with pytest.raises(AslRuntimeError, match="表 .* はありません"):
        _run(
            'say toml_section_keys("title = \'memo\'\n", "title");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="辞書で書いて"):
        _run('say json_lines_values("[1]\n", "name");', capsys)
    with pytest.raises(AslRuntimeError, match="ありません"):
        _run(
            'say json_lines_values(to_json_lines([{"name": "egg"}]), "count");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="空"):
        _run('say json_lines_values("", "");', capsys)
    with pytest.raises(AslRuntimeError, match="parse_query_string"):
        _run('say count_query_string_pairs("a=1&a=2");', capsys)
    with pytest.raises(AslRuntimeError, match="TOML"):
        _run('say count_toml_sections("x = \n");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say count_key_values(2);", capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe count_key_values(text) {\n  serve 99;\n}\n"
        'say count_key_values("a=1\n");',
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_repl_can_use_data_formats9(capsys):
    lines = iter(
        [
            'count_key_values("a=1")',
            'toml_section_keys("[pantry]", "pantry")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "key_values_to_json_lines" in out
    assert "count_toml_sections" in out


def test_cli_e2e_archiving(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        "say json_lines_to_query_string("
        'query_string_to_json_lines("a=1"));\n'
        'say count_toml_sections("[pantry]\n");\n',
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
