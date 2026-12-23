"""Phase 74 データ形式の拡充 4 のテスト（#74）。

parse_toml / to_toml / is_valid_toml / ini_to_json /
json_to_ini / key_values_to_json / json_to_key_values /
format_ini / sort_ini / sort_key_values / format_query_string /
csv_column / markdown_table_shape を、字句解析から評価・CLI・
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


# 📌 TOML の読み書きと検証
def test_parse_toml(capsys):
    out = _run(
        "say parse_toml(\"name = 'egg'\ncount = 2\n"
        "price = 1.5\nfresh = true\ntags = ['a', 'b']\n"
        "[shop]\nplace = 'market'\n\");"
        " say parse_toml(\"\");"
        " say parse_toml(\"day = 2026-12-24\n\");"
        " say parse_toml(\"at = 13:05:09\n\");",
        capsys,
    )

    assert out == (
        'AURORA: {"name": "egg", "count": 2, "price": 1.5, '
        '"fresh": true, "tags": ["a", "b"], '
        '"shop": {"place": "market"}}\n'
        "AURORA: {}\n"
        'AURORA: {"day": "2026-12-24"}\n'
        'AURORA: {"at": "13:05:09"}\n'
    )


def test_to_toml_round_trip(capsys):
    out = _run(
        'add data = {"name": "egg", "count": 2,'
        ' "tags": ["a", "b"], "shop": {"place": "market"},'
        ' "items": [{"name": "egg"}, {"name": "milk"}]};'
        " say to_toml(data);"
        " say parse_toml(to_toml(data)) == data;"
        " say to_toml({});"
        ' say to_toml({"a b": {"c": 1}});',
        capsys,
    )

    assert out == (
        'AURORA: name = "egg"\ncount = 2\ntags = ["a", "b"]\n'
        '\n[shop]\nplace = "market"\n'
        '\n[[items]]\nname = "egg"\n'
        '\n[[items]]\nname = "milk"\n'
        "\nAURORA: true\n"
        "AURORA: \n"
        'AURORA: ["a b"]\nc = 1\n\n'
    )


def test_is_valid_toml(capsys):
    out = _run(
        "say is_valid_toml(\"a = 1\n\");"
        " say is_valid_toml(\"\");"
        " say is_valid_toml(\"a = \n\");"
        " say is_valid_toml(\"a = 1\na = 2\n\");"
        " say is_valid_toml(\"a = inf\n\");",
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\nAURORA: false\n"
    )


def test_toml_errors(capsys):
    with pytest.raises(AslRuntimeError, match="TOML として読めません"):
        _run("say parse_toml(\"a = \n\");", capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say parse_toml(2);", capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say is_valid_toml(2);", capsys)
    with pytest.raises(AslRuntimeError, match="辞書"):
        _run("say to_toml([1]);", capsys)
    with pytest.raises(AslRuntimeError, match="自分自身"):
        _run(
            'add data = {}; data["self"] = data;'
            " say to_toml(data);",
            capsys,
        )


# 📌 INI・キーと値の行と JSON の変換
def test_ini_and_key_values_json(capsys):
    out = _run(
        "say ini_to_json(\"[shop]\nname=egg\n\", 0);"
        " say json_to_ini(to_json({\"shop\": {\"name\": \"egg\"}}));"
        " say key_values_to_json(\"name=egg\n\", 0);"
        " say json_to_key_values(to_json({\"name\": \"egg\"}));",
        capsys,
    )

    assert out == (
        'AURORA: {\n"shop": {\n"name": "egg"\n}\n}\n'
        "AURORA: [shop]\nname=egg\n\n"
        'AURORA: {\n"name": "egg"\n}\n'
        "AURORA: name=egg\n\n"
    )


def test_json_conversion_errors(capsys):
    with pytest.raises(AslRuntimeError, match="辞書の JSON"):
        _run("say json_to_ini(\"[1]\");", capsys)
    with pytest.raises(AslRuntimeError, match="辞書の JSON"):
        _run("say json_to_key_values(\"2\");", capsys)
    with pytest.raises(AslRuntimeError, match="字下げの幅"):
        _run("say ini_to_json(\"\", 9);", capsys)


# 📌 整形と並び替え
def test_format_and_sort(capsys):
    out = _run(
        "say format_ini(\"; memo\n[shop]\nname = egg\n\");"
        " say sort_ini(\"[b]\ny=2\nx=1\n[a]\nz=3\n\");"
        " say sort_key_values(\"b=2\na=1\n\");"
        " say format_query_string(\"?b=2&a=egg\");"
        " say format_query_string(\"\");",
        capsys,
    )

    assert out == (
        "AURORA: [shop]\nname=egg\n\n"
        "AURORA: [a]\nz=3\n\n[b]\nx=1\ny=2\n\n"
        "AURORA: a=1\nb=2\n\n"
        "AURORA: a=egg&b=2\n"
        "AURORA: \n"
    )


# 📌 CSV の列と Markdown 表の形
def test_csv_column_and_markdown_shape(capsys):
    out = _run(
        "add table = \"name,count\negg,2\nmilk,1\n\";"
        " say csv_column(table, \"name\");"
        " say csv_column(table, 1);"
        " say csv_column(\"name;count\negg;2\n\", \"count\", \";\");"
        " say markdown_table_shape(csv_to_markdown_table(table));",
        capsys,
    )

    assert out == (
        'AURORA: ["egg", "milk"]\n'
        'AURORA: ["2", "1"]\n'
        'AURORA: ["2"]\n'
        'AURORA: {"rows": 3, "columns": 2}\n'
    )


def test_csv_column_errors(capsys):
    with pytest.raises(AslRuntimeError, match="見出しの行"):
        _run("say csv_column(\"\", \"name\");", capsys)
    with pytest.raises(AslRuntimeError, match="見出しにありません"):
        _run("say csv_column(\"a\n1\n\", \"b\");", capsys)
    with pytest.raises(AslRuntimeError, match="列の位置"):
        _run("say csv_column(\"a\n1\n\", 1);", capsys)
    with pytest.raises(AslRuntimeError, match="列は見出しの名前か"):
        _run("say csv_column(\"a\n1\n\", true);", capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe parse_toml(text) {\n  serve \"mine\";\n}\n"
        "say parse_toml(\"a = 1\n\");",
        capsys,
    )

    assert out == "AURORA: mine\n"


def test_repl_can_use_toml(capsys):
    lines = iter(
        [
            "is_valid_toml(\"a = 1\")",
            "csv_column(\"a,b\\n1,2\", \"b\")",
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "true" in out
    assert "parse_toml" in out
    assert "csv_column" in out


def test_cli_e2e_bottling(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        "say is_valid_toml(\"a = 1\n\");\n"
        "say markdown_table_shape(\"| a |\n| --- |\n| 1 |\n\");\n",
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
        "AURORA: true\n"
        'AURORA: {"rows": 2, "columns": 1}\n'
    )
