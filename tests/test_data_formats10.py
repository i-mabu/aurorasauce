"""Phase 140 データ形式の拡充 10 のテスト（#140）。

ini_to_markdown_table / markdown_table_to_ini /
toml_to_markdown_table / markdown_table_to_toml /
key_values_to_markdown_table / markdown_table_to_key_values /
query_string_to_markdown_table / markdown_table_to_query_string /
toml_to_json_lines / json_lines_to_toml / ini_section_keys /
toml_key_counts / count_toml_entries を、字句解析から評価・
CLI・対話モードまで通して確認する。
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


# 📌 INI・TOML と Markdown 表の変換
def test_sections_markdown_table(capsys):
    out = _run(
        'say ini_to_markdown_table("[pantry]\negg=3\n\n[fridge]\n");'
        " say markdown_table_to_ini("
        'ini_to_markdown_table("[pantry]\negg=3\n\n[fridge]\n"));'
        ' say ini_to_markdown_table("");'
        ' say markdown_table_to_ini(ini_to_markdown_table(""));'
        ' say toml_to_markdown_table("[pantry]\negg = 3\n'
        'fresh = true\n\n[fridge]\n");'
        " say markdown_table_to_toml("
        'toml_to_markdown_table("[pantry]\negg = 3\n\n[fridge]\n"));'
        ' say toml_to_markdown_table("");',
        capsys,
    )

    assert out == (
        "AURORA: | section | key | value |\n"
        "| --- | --- | --- |\n"
        "| pantry | egg | 3 |\n"
        "| fridge |  |  |\n"
        "\n"
        "AURORA: [pantry]\n"
        "egg=3\n"
        "\n"
        "[fridge]\n"
        "\n"
        "AURORA: | section | key | value |\n"
        "| --- | --- | --- |\n"
        "\n"
        "AURORA: \n"
        "AURORA: | section | key | value |\n"
        "| --- | --- | --- |\n"
        "| pantry | egg | 3 |\n"
        "| pantry | fresh | true |\n"
        "| fridge |  |  |\n"
        "\n"
        "AURORA: [pantry]\n"
        'egg = "3"\n'
        "\n"
        "[fridge]\n"
        "\n"
        "AURORA: | section | key | value |\n"
        "| --- | --- | --- |\n"
        "\n"
    )


def test_sections_markdown_table_errors(capsys):
    with pytest.raises(AslRuntimeError, match="見出しは"):
        _run(
            'say markdown_table_to_ini("| name | count |\n'
            '| --- | --- |\n| egg | 3 |\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="重なって"):
        _run(
            "say markdown_table_to_toml("
            '"| section | key | value |\n| --- | --- | --- |\n'
            '| pantry | egg | 3 |\n| pantry | egg | 2 |\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="値も空"):
        _run(
            "say markdown_table_to_ini("
            '"| section | key | value |\n| --- | --- | --- |\n'
            '| pantry |  | 3 |\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="表（辞書）"):
        _run(
            'say toml_to_markdown_table("title = 1\n");', capsys
        )
    with pytest.raises(AslRuntimeError, match="真偽値だけ"):
        _run(
            'say toml_to_markdown_table("[pantry]\n'
            'egg = [3]\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="parse_ini"):
        _run('say ini_to_markdown_table("egg=3\n");', capsys)


# 📌 キーと値の行・クエリ文字列と Markdown 表の変換
def test_pairs_markdown_table(capsys):
    out = _run(
        'say key_values_to_markdown_table("egg=3\nmilk=2\n");'
        " say markdown_table_to_key_values("
        'key_values_to_markdown_table("egg=3\nmilk=2\n"));'
        ' say key_values_to_markdown_table("");'
        ' say query_string_to_markdown_table("egg=3&note=egg+box");'
        " say markdown_table_to_query_string("
        'query_string_to_markdown_table("egg=3&note=egg+box"));'
        ' say query_string_to_markdown_table("");',
        capsys,
    )

    assert out == (
        "AURORA: | key | value |\n"
        "| --- | --- |\n"
        "| egg | 3 |\n"
        "| milk | 2 |\n"
        "\n"
        "AURORA: egg=3\n"
        "milk=2\n"
        "\n"
        "AURORA: | key | value |\n"
        "| --- | --- |\n"
        "\n"
        "AURORA: | key | value |\n"
        "| --- | --- |\n"
        "| egg | 3 |\n"
        "| note | egg box |\n"
        "\n"
        "AURORA: egg=3&note=egg+box\n"
        "AURORA: | key | value |\n"
        "| --- | --- |\n"
        "\n"
    )


def test_pairs_markdown_table_errors(capsys):
    with pytest.raises(AslRuntimeError, match="見出しは"):
        _run(
            'say markdown_table_to_key_values("| name | count |\n'
            '| --- | --- |\n| egg | 3 |\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="重なって"):
        _run(
            "say markdown_table_to_query_string("
            '"| key | value |\n| --- | --- |\n'
            '| egg | 3 |\n| egg | 2 |\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="使えません"):
        _run(
            "say markdown_table_to_key_values("
            '"| key | value |\n| --- | --- |\n'
            '| egg box | 3 |\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="空"):
        _run(
            "say markdown_table_to_query_string("
            '"| key | value |\n| --- | --- |\n|  | 3 |\n");',
            capsys,
        )


# 📌 TOML と JSON Lines の変換
def test_toml_json_lines(capsys):
    out = _run(
        'say toml_to_json_lines("[pantry]\negg = 3\n'
        'fresh = true\n\n[fridge]\n");'
        " say json_lines_to_toml("
        'toml_to_json_lines("[pantry]\negg = 3\n'
        'fresh = true\n\n[fridge]\n"));'
        ' say toml_to_json_lines("");'
        ' say json_lines_to_toml("");',
        capsys,
    )

    assert out == (
        'AURORA: {"section": "pantry", "key": "egg", "value": 3}\n'
        '{"section": "pantry", "key": "fresh", "value": true}\n'
        '{"section": "fridge", "key": "", "value": ""}\n'
        "\n"
        "AURORA: [pantry]\n"
        "egg = 3\n"
        "fresh = true\n"
        "\n"
        "[fridge]\n"
        "\n"
        "AURORA: \n"
        "AURORA: \n"
    )


def test_toml_json_lines_errors(capsys):
    with pytest.raises(AslRuntimeError, match="辞書で書いて"):
        _run(
            'say json_lines_to_toml(to_json_lines([{"key": "a"}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="文字列で書いて"):
        _run(
            "say json_lines_to_toml(to_json_lines("
            '[{"section": 1, "key": "egg", "value": 3}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="真偽値だけ"):
        _run(
            "say json_lines_to_toml(to_json_lines("
            '[{"section": "pantry", "key": "egg", '
            '"value": [3]}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="重なって"):
        _run(
            "say json_lines_to_toml(to_json_lines("
            '[{"section": "pantry", "key": "egg", "value": 3}, '
            '{"section": "pantry", "key": "egg", "value": 2}]));',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="表（辞書）"):
        _run('say toml_to_json_lines("title = 1\n");', capsys)


# 📌 キーの取り出しと件数の集計
def test_extract_and_counts(capsys):
    out = _run(
        'say ini_section_keys("[pantry]\negg=3\nmilk=2\n", "pantry");'
        ' say ini_section_keys("[fridge]\n", "fridge");'
        ' say toml_key_counts("[pantry]\negg = 3\nmilk = 2\n'
        '\n[fridge]\n");'
        ' say toml_key_counts("title = 1\n[pantry]\negg = 3\n");'
        ' say count_toml_entries("[pantry]\negg = 3\nmilk = 2\n'
        '\n[fridge]\n");'
        ' say count_toml_entries("");',
        capsys,
    )

    assert out == (
        'AURORA: ["egg", "milk"]\n'
        "AURORA: []\n"
        'AURORA: {"pantry": 2, "fridge": 0}\n'
        'AURORA: {"pantry": 1}\n'
        "AURORA: 2\n"
        "AURORA: 0\n"
    )


def test_extract_and_counts_errors(capsys):
    with pytest.raises(AslRuntimeError, match="セクション .* はありません"):
        _run(
            'say ini_section_keys("[pantry]\n", "fridge");', capsys
        )
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say count_toml_entries(2);", capsys)
    with pytest.raises(AslRuntimeError, match="TOML"):
        _run('say toml_key_counts("x = \n");', capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe count_toml_entries(text) {\n  serve 99;\n}\n"
        'say count_toml_entries("[pantry]\n");',
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_repl_can_use_data_formats10(capsys):
    lines = iter(
        [
            'count_toml_entries("[pantry]")',
            'ini_section_keys("[pantry]", "pantry")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "ini_to_markdown_table" in out
    assert "count_toml_entries" in out


def test_cli_e2e_ledgering(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        "say markdown_table_to_query_string("
        'query_string_to_markdown_table("a=1"));\n'
        'say count_toml_entries("[pantry]\negg = 3\n");\n',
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
