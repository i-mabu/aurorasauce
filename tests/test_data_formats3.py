"""Phase 63 データ形式の拡充 3 のテスト（#63）。

is_valid_query_string / is_valid_key_values /
is_valid_markdown_table / parse_ini / to_ini / is_valid_ini /
json_lines_to_json / json_to_json_lines /
csv_to_markdown_table / markdown_table_to_csv / format_csv /
sort_csv / json_depth を、字句解析から評価・CLI・対話モード
まで通して確認する。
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


# 📌 既存形式の検証
def test_is_valid_existing_formats(capsys):
    out = _run(
        'say is_valid_query_string("a=1&b=2");'
        ' say is_valid_query_string("");'
        ' say is_valid_query_string("a=1&a=2");'
        ' say is_valid_key_values("a=1\n# メモ\n");'
        ' say is_valid_key_values("a\n");'
        ' say is_valid_markdown_table("| a |\n| --- |\n| 1 |\n");'
        ' say is_valid_markdown_table("");'
        ' say is_valid_markdown_table("| a |\n| 1 |\n");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: false\nAURORA: false\n"
    )


def test_is_valid_existing_formats_require_string(capsys):
    for name in (
        "is_valid_query_string",
        "is_valid_key_values",
        "is_valid_markdown_table",
        "is_valid_ini",
    ):
        with pytest.raises(AslRuntimeError, match="文字列だけ"):
            _run(f"say {name}(2);", capsys)


# 📌 INI の読み書き
def test_parse_and_to_ini(capsys):
    out = _run(
        'add settings = parse_ini("; メモ\n[買い物]\n名前 = 卵\n'
        '個数=2\n\n[メモ]\n店=市場\n");'
        " say settings;"
        " say to_ini(settings);"
        ' say parse_ini("");'
        " say to_ini({});"
        ' say is_valid_ini("[a]\nb=1\n");'
        ' say is_valid_ini("b=1\n");',
        capsys,
    )

    assert out == (
        'AURORA: {"買い物": {"名前": "卵", "個数": "2"}, '
        '"メモ": {"店": "市場"}}\n'
        "AURORA: [買い物]\n名前=卵\n個数=2\n\n"
        "[メモ]\n店=市場\n\n"
        "AURORA: {}\nAURORA: \n"
        "AURORA: true\nAURORA: false\n"
    )


def test_parse_ini_errors(capsys):
    sources = [
        'say parse_ini("名前=卵\n");',
        'say parse_ini("[買い物]\n名前\n");',
        'say parse_ini("[買い物]\n名前=卵\n名前=牛乳\n");',
        'say parse_ini("[買い物]\n名前=卵\n[買い物]\n店=市場\n");',
        'say parse_ini("[買い物\n名前=卵\n");',
        'say parse_ini("[]\n名前=卵\n");',
        "say parse_ini(2);",
    ]
    for source in sources:
        with pytest.raises(AslRuntimeError, match="line 1"):
            _run(source, capsys)


def test_to_ini_errors(capsys):
    sources = [
        'say to_ini({"買い物": "卵"});',
        'say to_ini({"": {"名前": "卵"}});',
        'say to_ini({"[買い物]": {"名前": "卵"}});',
        'say to_ini({"買い物": {"": "卵"}});',
        'say to_ini({"買い物": {"材料": ["卵"]}});',
        "say to_ini([]);",
    ]
    for source in sources:
        with pytest.raises(AslRuntimeError, match="line 1"):
            _run(source, capsys)


def test_to_ini_scalar_values(capsys):
    out = _run(
        'say to_ini({"買い物": {"個数": 2, "済み": true}});',
        capsys,
    )

    assert out == "AURORA: [買い物]\n個数=2\n済み=true\n\n"


# 📌 JSON Lines と JSON の変換
def test_json_lines_conversions(capsys):
    out = _run(
        "say json_lines_to_json("
        'to_json_lines([{"名前": "卵"}, {"名前": "牛乳"}]));'
        " say json_lines_to_json("
        'to_json_lines([{"名前": "卵"}]), 0);'
        ' say json_lines_to_json("");'
        " say json_to_json_lines("
        'to_json([{"名前": "卵"}, {"名前": "牛乳"}]));'
        ' say json_to_json_lines("[]");',
        capsys,
    )

    assert out == (
        "AURORA: [\n  {\n"
        '    "名前": "卵"\n  },\n  {\n'
        '    "名前": "牛乳"\n  }\n]\n'
        "AURORA: [\n{\n"
        '"名前": "卵"\n}\n]\n'
        "AURORA: []\n"
        'AURORA: {"名前": "卵"}\n{"名前": "牛乳"}\n\n'
        "AURORA: \n"
    )


def test_json_lines_conversion_errors(capsys):
    sources = [
        'say json_lines_to_json("[1,\n");',
        'say json_lines_to_json("[1]", 9);',
        'say json_lines_to_json("[1]", "2");',
        "say json_lines_to_json(2);",
        'say json_to_json_lines("{\\"名前\\": \\"卵\\"}");',
        "say json_to_json_lines(2);",
    ]
    for source in sources[:4] + sources[5:]:
        with pytest.raises(AslRuntimeError, match="line 1"):
            _run(source, capsys)
    with pytest.raises(AslRuntimeError, match="リストの JSON"):
        _run('say json_to_json_lines(to_json({"名前": "卵"}));', capsys)


# 📌 CSV と Markdown 表の変換、CSV の整形と並び替え
def test_csv_markdown_conversions(capsys):
    out = _run(
        'add table = "名前,個数\n牛乳,1\n卵,2\n";'
        " say csv_to_markdown_table(table);"
        ' say csv_to_markdown_table("");'
        " say markdown_table_to_csv(csv_to_markdown_table(table));"
        " say markdown_table_to_csv("
        'csv_to_markdown_table(table), "tab");',
        capsys,
    )

    assert out == (
        "AURORA: | 名前 | 個数 |\n| --- | --- |\n"
        "| 牛乳 | 1 |\n| 卵 | 2 |\n\n"
        "AURORA: \n"
        "AURORA: 名前,個数\n牛乳,1\n卵,2\n\n"
        "AURORA: 名前\t個数\n牛乳\t1\n卵\t2\n\n"
    )


def test_format_csv(capsys):
    out = _run(
        'say format_csv("名前;個数\n卵;2\n", ";");'
        ' say format_csv("");',
        capsys,
    )

    assert out == "AURORA: 名前;個数\n卵;2\n\nAURORA: \n"


def test_sort_csv(capsys):
    out = _run(
        'add table = "名前,個数\n牛乳,1\n卵,2\n牛乳,3\n";'
        ' say sort_csv(table, "名前");'
        " say sort_csv(table, 1);"
        ' say sort_csv("名前;個数\n牛乳;1\n卵;2\n", "名前", ";");'
        ' say sort_csv("名前,個数\n", "名前");',
        capsys,
    )

    assert out == (
        "AURORA: 名前,個数\n卵,2\n牛乳,1\n牛乳,3\n\n"
        "AURORA: 名前,個数\n牛乳,1\n卵,2\n牛乳,3\n\n"
        "AURORA: 名前;個数\n卵;2\n牛乳;1\n\n"
        "AURORA: 名前,個数\n\n"
    )


def test_csv_conversion_errors(capsys):
    sources = [
        'say csv_to_markdown_table("a,b\n1\n");',
        "say csv_to_markdown_table(2);",
        'say markdown_table_to_csv("| a |\n| 1 |\n");',
        'say markdown_table_to_csv("| a |\n| --- |\n", "ab");',
        'say format_csv("a,b\n1\n");',
        'say sort_csv("", "名前");',
        'say sort_csv("名前,個数\n卵,2\n", "店");',
        'say sort_csv("名前,個数\n卵,2\n", 2);',
        'say sort_csv("名前,個数\n卵,2\n", -1);',
        'say sort_csv("名前,個数\n卵,2\n", true);',
        'say sort_csv("名前,個数\n卵,2\n", 0.5);',
    ]
    for source in sources:
        with pytest.raises(AslRuntimeError, match="line 1"):
            _run(source, capsys)


# 📌 JSON の深さ
def test_json_depth(capsys):
    out = _run(
        "say json_depth(2);"
        ' say json_depth("卵");'
        " say json_depth(true);"
        " say json_depth([]);"
        " say json_depth({});"
        " say json_depth([1, [2]]);"
        ' say json_depth({"材料": {"卵": [2]}});',
        capsys,
    )

    assert out == (
        "AURORA: 0\nAURORA: 0\nAURORA: 0\nAURORA: 1\n"
        "AURORA: 1\nAURORA: 2\nAURORA: 3\n"
    )


# 📌 同名レシピ優先
def test_user_recipe_takes_priority(capsys):
    out = _run(
        "recipe parse_ini(text) { serve {}; }"
        ' say parse_ini("[a]\nb=1\n");'
        " recipe json_depth(value) { serve 0; }"
        " say json_depth([1]);"
        " recipe sort_csv(text, column) { serve text; }"
        ' say sort_csv("a\n1\n", "a");',
        capsys,
    )

    assert out == "AURORA: {}\nAURORA: 0\nAURORA: a\n1\n\n"


# 📌 対話モードと CLI
def test_repl_can_convert_formats(capsys):
    lines = iter(
        [
            'is_valid_ini("[a]\nb=1")',
            'parse_ini("[a]\nb=1")',
            "json_depth([1, [2]])",
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "true" in out
    assert "parse_ini" in out
    assert "json_depth" in out


def test_cli_e2e_packing(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'say is_valid_ini("[a]\nb=1\n");\n'
        "say json_depth([1, [2]]);\n",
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
    assert result.stdout == "AURORA: true\nAURORA: 2\n"
