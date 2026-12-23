"""Phase 41 データ形式の拡充のテスト（#41）。

is_valid_json / format_json / minify_json / to_json_pretty /
parse_json_lines / to_json_lines / is_valid_csv / csv_header と、
CSV 4 件への区切り文字引数を、字句解析から評価・CLI・対話
モードまで通して確認する。文字列リテラルには引用符を書けない
ため、辞書を含む JSON はファイル経由か to_json の往復で用意する。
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


# 📌 JSON の検証
def test_is_valid_json(capsys, tmp_path):
    (tmp_path / "ok.json").write_text(
        '{"卵": [2, true]}', encoding="utf-8"
    )
    (tmp_path / "null.json").write_text(
        '{"卵": null}', encoding="utf-8"
    )

    out = _run(
        'say is_valid_json("[1, 2]");'
        ' say is_valid_json("2");'
        ' say is_valid_json(read_file("ok.json"));'
        ' say is_valid_json("[1,");'
        ' say is_valid_json("");'
        ' say is_valid_json(read_file("null.json"));'
        ' say is_valid_json("NaN");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\nAURORA: false\n"
        "AURORA: false\n"
    )


def test_is_valid_json_requires_string(capsys):
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say is_valid_json(2);", capsys)


# 📌 JSON の整形と圧縮
def test_format_json_default_indent(capsys):
    out = _run('say format_json("[1, [2, 3]]");', capsys)

    assert out == (
        "AURORA: [\n"
        "  1,\n"
        "  [\n"
        "    2,\n"
        "    3\n"
        "  ]\n"
        "]\n"
    )


def test_format_json_indent_width(capsys):
    out = _run(
        'say format_json("[1, 2]", 4);'
        ' say format_json("[1, 2]", 0);'
        ' say format_json("[1, 2]", 8.0);',
        capsys,
    )

    assert out == (
        "AURORA: [\n"
        "    1,\n"
        "    2\n"
        "]\n"
        "AURORA: [\n"
        "1,\n"
        "2\n"
        "]\n"
        "AURORA: [\n"
        "        1,\n"
        "        2\n"
        "]\n"
    )


def test_format_json_keeps_key_order_and_japanese(capsys, tmp_path):
    (tmp_path / "dish.json").write_text(
        '{"牛乳": 1, "卵": 2}', encoding="utf-8"
    )

    out = _run(
        'say format_json(read_file("dish.json"));', capsys
    )

    assert out == (
        "AURORA: {\n"
        '  "牛乳": 1,\n'
        '  "卵": 2\n'
        "}\n"
    )


def test_minify_json(capsys, tmp_path):
    (tmp_path / "dish.json").write_text(
        '{ "卵" : 2, "材料" : [ "牛乳" ] }', encoding="utf-8"
    )

    out = _run(
        'say minify_json("[ 1 , 2 ]");'
        ' say minify_json(read_file("dish.json"));',
        capsys,
    )

    assert out == (
        'AURORA: [1,2]\nAURORA: {"卵":2,"材料":["牛乳"]}\n'
    )


def test_to_json_pretty(capsys):
    out = _run(
        'say to_json_pretty({"卵": 2, "材料": ["牛乳"]});'
        ' say to_json_pretty([1, 2], 4);'
        " say parse_json(to_json_pretty([1, 2]));",
        capsys,
    )

    assert out == (
        "AURORA: {\n"
        '  "卵": 2,\n'
        '  "材料": [\n'
        '    "牛乳"\n'
        "  ]\n"
        "}\n"
        "AURORA: [\n"
        "    1,\n"
        "    2\n"
        "]\n"
        "AURORA: [1, 2]\n"
    )


def test_json_format_errors(capsys, tmp_path):
    (tmp_path / "null.json").write_text("[null]", encoding="utf-8")

    out = _run(
        'try { say format_json("[1,"); }'
        " rescue problem { say problem; }"
        ' try { say minify_json(read_file("null.json")); }'
        " rescue problem { say problem; }"
        ' try { say format_json("[1]", 9); }'
        " rescue problem { say problem; }"
        ' try { say format_json("[1]", -1); }'
        " rescue problem { say problem; }"
        ' try { say to_json_pretty([1], 2.5); }'
        " rescue problem { say problem; }"
        ' try { say to_json_pretty([1], true); }'
        " rescue problem { say problem; }"
        " try { say format_json(2); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "JSON として読めません" in out
    assert "null" in out
    assert "0 から 8 まで" in out
    assert "整数で書いてください" in out
    assert "文字列だけ" in out


# 📌 JSON Lines の読み書き
def test_parse_json_lines(capsys):
    out = _run(
        'add rows = parse_json_lines("[1]\n\n  \n[2, 3]\n");'
        " say rows; say count(rows);"
        ' say parse_json_lines("");',
        capsys,
    )

    assert out == "AURORA: [[1], [2, 3]]\nAURORA: 2\nAURORA: []\n"


def test_to_json_lines_and_round_trip(capsys):
    out = _run(
        'add text = to_json_lines([[1], {"卵": 2}]);'
        " say text;"
        " say parse_json_lines(text);"
        " say to_json_lines([]);",
        capsys,
    )

    assert out == (
        'AURORA: [1]\n{"卵": 2}\n'
        "\n"
        'AURORA: [[1], {"卵": 2}]\n'
        "AURORA: \n"
    )


def test_json_lines_errors(capsys, tmp_path):
    (tmp_path / "rows.jsonl").write_text(
        "[1]\n[2,\n[3]\n", encoding="utf-8"
    )

    out = _run(
        'try { say parse_json_lines(read_file("rows.jsonl")); }'
        " rescue problem { say problem; }"
        " try { say to_json_lines(2); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "JSON Lines の 2 行目" in out
    assert "リスト" in out


# 📌 CSV の検証と見出し
def test_is_valid_csv(capsys):
    out = _run(
        'say is_valid_csv("卵,2\n牛乳,1\n");'
        ' say is_valid_csv("卵,2\n牛乳\n");'
        ' say is_valid_csv("");'
        ' say is_valid_csv("卵;2\n牛乳;1\n", ";");'
        ' say is_valid_csv("卵;2\n牛乳\n", ";");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: false\n"
    )


def test_csv_header(capsys):
    out = _run(
        'say csv_header("名前,個数\n卵,2\n");'
        ' say csv_header("名前;個数\n卵;2\n", ";");'
        ' say csv_header("");'
        ' say csv_header("\n名前,個数\n");',
        capsys,
    )

    assert out == (
        'AURORA: ["名前", "個数"]\n'
        'AURORA: ["名前", "個数"]\n'
        "AURORA: []\n"
        'AURORA: ["名前", "個数"]\n'
    )


def test_csv_header_is_a_copy(capsys):
    out = _run(
        'add header = csv_header("名前,個数\n卵,2\n");'
        ' header[0] = "品名";'
        ' say csv_header("名前,個数\n卵,2\n");',
        capsys,
    )

    assert out == 'AURORA: ["名前", "個数"]\n'


# 📌 CSV の区切り文字
def test_parse_csv_with_delimiter(capsys):
    out = _run(
        'say parse_csv("卵;2\n牛乳;1\n", ";");'
        ' say parse_csv("卵\t2\n牛乳\t1\n", "tab");'
        ' say parse_csv("卵,2\n牛乳,1\n", ",");',
        capsys,
    )

    assert out == (
        'AURORA: [["卵", "2"], ["牛乳", "1"]]\n'
        'AURORA: [["卵", "2"], ["牛乳", "1"]]\n'
        'AURORA: [["卵", "2"], ["牛乳", "1"]]\n'
    )


def test_to_csv_with_delimiter_quotes(capsys):
    out = _run(
        'say to_csv([["卵", "a;b"], ["牛乳", 1]], ";");'
        ' say to_csv([["卵", "a,b"]], ";");'
        ' say to_csv([["卵", "a\tb"]], "tab");',
        capsys,
    )

    assert out == (
        'AURORA: 卵;"a;b"\n牛乳;1\n'
        "\n"
        "AURORA: 卵;a,b\n"
        "\n"
        'AURORA: 卵\t"a\tb"\n'
        "\n"
    )


def test_csv_records_with_delimiter_round_trip(capsys):
    out = _run(
        'add records = parse_csv_records("名前;個数\n卵;2\n", ";");'
        " say records;"
        ' say to_csv_records(records, "tab");'
        " say parse_csv_records("
        'to_csv_records(records, "tab"), "tab");',
        capsys,
    )

    assert out == (
        'AURORA: [{"名前": "卵", "個数": "2"}]\n'
        "AURORA: 名前\t個数\n卵\t2\n"
        "\n"
        'AURORA: [{"名前": "卵", "個数": "2"}]\n'
    )


def test_csv_delimiter_errors(capsys):
    out = _run(
        'try { say parse_csv("卵,2", ";;"); }'
        " rescue problem { say problem; }"
        ' try { say parse_csv("卵,2", ""); }'
        " rescue problem { say problem; }"
        " try { say to_csv([[1]], 2); }"
        " rescue problem { say problem; }"
        ' try { say is_valid_csv("卵,2", "\n"); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert '1 文字の文字列か "tab"' in out
    assert "その文字は使えません" in out


def test_csv_argument_errors(capsys):
    out = _run(
        "try { say is_valid_csv(2); }"
        " rescue problem { say problem; }"
        " try { say csv_header(2); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert out.count("文字列だけ") == 2


# 📌 同名レシピ優先
def test_user_recipe_takes_priority(capsys):
    out = _run(
        "recipe is_valid_json(text) { serve false; }"
        ' say is_valid_json("[1]");'
        " recipe csv_header(text) { serve []; }"
        ' say csv_header("名前,個数");',
        capsys,
    )

    assert out == "AURORA: false\nAURORA: []\n"


# 📌 対話モードと CLI
def test_repl_can_format_and_check(capsys):
    lines = iter(
        [
            'is_valid_json("[1, 2]")',
            'format_json("[1, 2]")',
            'csv_header("名前,個数")',
            'parse_csv("卵;2", ";")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "true" in out
    assert "is_valid_json" in out
    assert "csv_header" in out


def test_cli_e2e_ledger(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'say is_valid_json("[1, 2]");\n'
        'say minify_json("[ 1 , 2 ]");\n'
        'say csv_header("名前;個数", ";");\n',
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == (
        'AURORA: true\nAURORA: [1,2]\nAURORA: ["名前", "個数"]\n'
    )
    assert result.stderr == ""
