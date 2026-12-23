"""Phase 52 データ形式の拡充 2 のテスト（#52）。

is_valid_json_lines / sort_json / to_json_sorted / json_keys /
csv_shape / csv_to_json / json_to_csv / parse_query_string /
to_query_string / parse_key_values / to_key_values /
parse_markdown_table / to_markdown_table を、字句解析から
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


# 📌 JSON Lines の検証とキーの並び替え
def test_is_valid_json_lines(capsys):
    out = _run(
        'say is_valid_json_lines("[1]\n\n[2, 3]\n");'
        ' say is_valid_json_lines("");'
        ' say is_valid_json_lines("[1]\n[2,");'
        ' say is_valid_json_lines("[null]");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\n"
    )


def test_is_valid_json_lines_requires_string(capsys):
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say is_valid_json_lines(2);", capsys)


def test_sort_json_and_to_json_sorted(capsys):
    out = _run(
        'add dish = {"牛乳": 1, "材料": {"小麦粉": 3, "卵": 2}};'
        " say to_json_sorted(dish);"
        " say sort_json(to_json(dish), 0);"
        " say keys(dish);",
        capsys,
    )

    assert out == (
        "AURORA: {\n"
        '  "材料": {\n'
        '    "卵": 2,\n'
        '    "小麦粉": 3\n'
        "  },\n"
        '  "牛乳": 1\n'
        "}\n"
        "AURORA: {\n"
        '"材料": {\n'
        '"卵": 2,\n'
        '"小麦粉": 3\n'
        "},\n"
        '"牛乳": 1\n'
        "}\n"
        'AURORA: ["牛乳", "材料"]\n'
    )


def test_sort_json_errors(capsys):
    out = _run(
        'try { say sort_json("[1,"); }'
        " rescue problem { say problem; }"
        ' try { say sort_json("[1]", 9); }'
        " rescue problem { say problem; }"
        " try { say to_json_sorted([1], true); }"
        " rescue problem { say problem; }"
        " try { say sort_json(2); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "JSON として読めません" in out
    assert "0 から 8 まで" in out
    assert "整数で書いてください" in out
    assert "文字列だけ" in out


def test_json_keys(capsys):
    out = _run(
        'say json_keys(to_json({"牛乳": 1, "卵": 2}));'
        ' say json_keys(to_json({}));',
        capsys,
    )

    assert out == 'AURORA: ["牛乳", "卵"]\nAURORA: []\n'


def test_json_keys_errors(capsys):
    out = _run(
        'try { say json_keys("[1, 2]"); }'
        " rescue problem { say problem; }"
        ' try { say json_keys("2"); }'
        " rescue problem { say problem; }"
        " try { say json_keys(2); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert out.count("辞書の JSON だけ") == 2
    assert "文字列だけ" in out


# 📌 CSV の形と JSON との相互変換
def test_csv_shape(capsys):
    out = _run(
        'say csv_shape("名前,個数\n卵,2\n牛乳,1\n");'
        ' say csv_shape("名前;個数\n卵;2\n", ";");'
        ' say csv_shape("");'
        ' say csv_shape("\n卵,2\n");',
        capsys,
    )

    assert out == (
        'AURORA: {"rows": 3, "columns": 2}\n'
        'AURORA: {"rows": 2, "columns": 2}\n'
        'AURORA: {"rows": 0, "columns": 0}\n'
        'AURORA: {"rows": 1, "columns": 2}\n'
    )


def test_csv_shape_errors(capsys):
    out = _run(
        'try { say csv_shape("卵,2\n牛乳\n"); }'
        " rescue problem { say problem; }"
        " try { say csv_shape(2); }"
        " rescue problem { say problem; }"
        ' try { say csv_shape("卵,2", ";;"); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert "CSV として読めません" in out
    assert "文字列だけ" in out
    assert '1 文字の文字列か "tab"' in out


def test_csv_to_json(capsys):
    out = _run(
        'say csv_to_json("名前;個数\n卵;2\n牛乳;1\n", ";");'
        ' say csv_to_json("");'
        ' say csv_to_json("名前,個数\n");',
        capsys,
    )

    assert out == (
        "AURORA: [\n"
        "  {\n"
        '    "名前": "卵",\n'
        '    "個数": "2"\n'
        "  },\n"
        "  {\n"
        '    "名前": "牛乳",\n'
        '    "個数": "1"\n'
        "  }\n"
        "]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


def test_csv_to_json_errors(capsys):
    out = _run(
        'try { say csv_to_json("名前,名前\n卵,牛乳\n"); }'
        " rescue problem { say problem; }"
        ' try { say csv_to_json(",個数\n卵,2\n"); }'
        " rescue problem { say problem; }"
        " try { say csv_to_json(2); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "重なっています" in out
    assert "見出しは空にできません" in out
    assert "文字列だけ" in out


def test_json_to_csv_records(capsys):
    out = _run(
        "add records = "
        '[{"名前": "卵", "個数": 2}, {"名前": "牛乳", "メモ": "冷蔵"}];'
        ' say json_to_csv(to_json(records), "tab");'
        ' say json_to_csv("[]");',
        capsys,
    )

    assert out == (
        "AURORA: 名前\t個数\tメモ\n"
        "卵\t2\t\n"
        "牛乳\t\t冷蔵\n"
        "\n"
        "AURORA: \n"
    )


def test_json_to_csv_rows(capsys):
    out = _run(
        'add rows = [["名前", "個数"], ["卵", 2], ["牛乳", true]];'
        " say json_to_csv(to_json(rows));",
        capsys,
    )

    assert out == "AURORA: 名前,個数\n卵,2\n牛乳,true\n\n"


def test_json_csv_round_trip(capsys):
    out = _run(
        'add table = "名前,個数\n卵,2\n牛乳,1\n";'
        " say json_to_csv(csv_to_json(table)) == table;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_json_to_csv_errors(capsys):
    out = _run(
        'try { say json_to_csv(to_json({"名前": "卵"})); }'
        " rescue problem { say problem; }"
        ' try { say json_to_csv(to_json([{"名前": "卵"}, ["牛乳"]])); }'
        " rescue problem { say problem; }"
        ' try { say json_to_csv(to_json([["名前"], ["卵", 2]])); }'
        " rescue problem { say problem; }"
        ' try { say json_to_csv(to_json([{"名前": ["卵"]}])); }'
        " rescue problem { say problem; }"
        " try { say json_to_csv(2); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "リストの JSON だけ" in out
    assert "辞書だけかリストだけ" in out
    assert "列ですが" in out
    assert "文字列か数値か真偽値だけ" in out
    assert "文字列だけ" in out


# 📌 クエリ文字列
def test_parse_query_string(capsys):
    out = _run(
        'say parse_query_string("?名前=卵+牛乳&個数=2&メモ");'
        ' say parse_query_string("");'
        ' say parse_query_string("?");'
        ' say parse_query_string("a=%E5%8D%B5&b=x%3Dy");',
        capsys,
    )

    assert out == (
        'AURORA: {"名前": "卵 牛乳", "個数": "2", "メモ": ""}\n'
        "AURORA: {}\n"
        "AURORA: {}\n"
        'AURORA: {"a": "卵", "b": "x=y"}\n'
    )


def test_to_query_string_and_round_trip(capsys):
    out = _run(
        'add query = to_query_string('
        '{"名前": "卵 牛乳", "個数": 2, "冷蔵": true});'
        " say query;"
        " say parse_query_string(query);"
        " say to_query_string({});",
        capsys,
    )

    assert out == (
        "AURORA: %E5%90%8D%E5%89%8D=%E5%8D%B5+%E7%89%9B%E4%B9%B3"
        "&%E5%80%8B%E6%95%B0=2&%E5%86%B7%E8%94%B5=true\n"
        'AURORA: {"名前": "卵 牛乳", "個数": "2", "冷蔵": "true"}\n'
        "AURORA: \n"
    )


def test_query_string_errors(capsys):
    out = _run(
        'try { say parse_query_string("a=1&a=2"); }'
        " rescue problem { say problem; }"
        ' try { say parse_query_string("a=1&&b=2"); }'
        " rescue problem { say problem; }"
        ' try { say parse_query_string("=1"); }'
        " rescue problem { say problem; }"
        ' try { say parse_query_string("a=%2"); }'
        " rescue problem { say problem; }"
        ' try { say parse_query_string("a=%FF"); }'
        " rescue problem { say problem; }"
        ' try { say parse_query_string("a=1#top"); }'
        " rescue problem { say problem; }"
        ' try { say to_query_string({"": 1}); }'
        " rescue problem { say problem; }"
        ' try { say to_query_string({"a": [1]}); }'
        " rescue problem { say problem; }"
        " try { say parse_query_string(2); }"
        " rescue problem { say problem; }"
        " try { say to_query_string([1]); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "重なっています" in out
    assert "組は空にできません" in out
    assert "キーは空にできません" in out
    assert "% の形が違います" in out
    assert "UTF-8 として読めません" in out
    assert "# は入れられません" in out
    assert "文字列か数値か真偽値だけ" in out
    assert "文字列だけ" in out
    assert "辞書だけ" in out


# 📌 キーと値の行
def test_parse_key_values(capsys):
    out = _run(
        'say parse_key_values("# 材料\n名前 = パンケーキ\n\n'
        '個数=2\nメモ=冷蔵庫 # 上段\n式=a=b\n");'
        ' say parse_key_values("");',
        capsys,
    )

    assert out == (
        'AURORA: {"名前": "パンケーキ", "個数": "2", '
        '"メモ": "冷蔵庫 # 上段", "式": "a=b"}\n'
        "AURORA: {}\n"
    )


def test_to_key_values_and_round_trip(capsys):
    out = _run(
        'add text = to_key_values('
        '{"名前": "パンケーキ", "個数": 2, "冷蔵": true});'
        " say text;"
        " say parse_key_values(text);"
        " say to_key_values({});",
        capsys,
    )

    assert out == (
        "AURORA: 名前=パンケーキ\n個数=2\n冷蔵=true\n"
        "\n"
        'AURORA: {"名前": "パンケーキ", "個数": "2", "冷蔵": "true"}\n'
        "AURORA: \n"
    )


def test_key_values_errors(capsys):
    out = _run(
        'try { say parse_key_values("名前 パンケーキ"); }'
        " rescue problem { say problem; }"
        ' try { say parse_key_values("名前=卵\n名前=牛乳"); }'
        " rescue problem { say problem; }"
        ' try { say parse_key_values("名 前=卵"); }'
        " rescue problem { say problem; }"
        ' try { say to_key_values({"名 前": "卵"}); }'
        " rescue problem { say problem; }"
        ' try { say to_key_values({"名前": "卵\n牛乳"}); }'
        " rescue problem { say problem; }"
        ' try { say to_key_values({"名前": ["卵"]}); }'
        " rescue problem { say problem; }"
        " try { say parse_key_values(2); }"
        " rescue problem { say problem; }"
        " try { say to_key_values([1]); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "「キー=値」の形" in out
    assert "重なっています" in out
    assert "使えません" in out
    assert "書けない文字" in out
    assert "文字列か数値か真偽値だけ" in out
    assert "文字列だけ" in out
    assert "辞書だけ" in out


# 📌 Markdown 表
def test_to_markdown_table(capsys):
    out = _run(
        'say to_markdown_table([["名前", "個数"], ["卵", 2], '
        '["牛乳|豆乳", true]]);'
        ' say to_markdown_table([["名前", "個数"]]);'
        " say to_markdown_table([]);",
        capsys,
    )

    assert out == (
        "AURORA: | 名前 | 個数 |\n"
        "| --- | --- |\n"
        "| 卵 | 2 |\n"
        "| 牛乳\\|豆乳 | true |\n"
        "\n"
        "AURORA: | 名前 | 個数 |\n"
        "| --- | --- |\n"
        "\n"
        "AURORA: \n"
    )


def test_parse_markdown_table(capsys):
    out = _run(
        'say parse_markdown_table("\n| 名前 | 個数 |\n'
        "| :--- | ---: |\n| 卵 | 2 |\n"
        '| 牛乳\\|豆乳 | 1 |\n\n");'
        ' say parse_markdown_table("名前 | 個数\n--- | ---\n");',
        capsys,
    )

    assert out == (
        'AURORA: [["名前", "個数"], ["卵", "2"], '
        '["牛乳|豆乳", "1"]]\n'
        'AURORA: [["名前", "個数"]]\n'
    )


def test_markdown_table_round_trip(capsys):
    out = _run(
        'add rows = [["名前", "個数"], ["卵", "2"]];'
        " say parse_markdown_table(to_markdown_table(rows)) == rows;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_markdown_table_errors(capsys):
    out = _run(
        'try { say parse_markdown_table("| 名前 |"); }'
        " rescue problem { say problem; }"
        ' try { say parse_markdown_table("名前 | 個数\n卵 | 2"); }'
        " rescue problem { say problem; }"
        ' try { say parse_markdown_table('
        '"名前 | 個数\n--- | ---\n卵"); }'
        " rescue problem { say problem; }"
        ' try { say parse_markdown_table('
        '"名前 | 個数\n--- | ---\n\n卵 | 2"); }'
        " rescue problem { say problem; }"
        ' try { say to_markdown_table([["名前"], ["卵", 2]]); }'
        " rescue problem { say problem; }"
        ' try { say to_markdown_table([["名前"], "卵"]); }'
        " rescue problem { say problem; }"
        ' try { say to_markdown_table([[]]); }'
        " rescue problem { say problem; }"
        ' try { say to_markdown_table([["名前"], [["卵"]]]); }'
        " rescue problem { say problem; }"
        " try { say parse_markdown_table(2); }"
        " rescue problem { say problem; }"
        " try { say to_markdown_table(2); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert "見出しと区切りの行" in out
    assert "--- の区切り" in out
    assert "列ですが" in out
    assert "空にできません" in out
    assert "リストで書いてください" in out
    assert "空のリストにできません" in out
    assert "文字列か数値か真偽値だけ" in out
    assert "文字列だけ" in out
    assert "リストだけ" in out


# 📌 同名レシピ優先
def test_user_recipe_takes_priority(capsys):
    out = _run(
        "recipe json_keys(text) { serve []; }"
        ' say json_keys(to_json({"卵": 2}));'
        " recipe parse_query_string(text) { serve {}; }"
        ' say parse_query_string("a=1");'
        " recipe to_markdown_table(rows) { serve \"表\"; }"
        ' say to_markdown_table([["名前"]]);',
        capsys,
    )

    assert out == "AURORA: []\nAURORA: {}\nAURORA: 表\n"


# 📌 対話モードと CLI
def test_repl_can_convert_formats(capsys):
    lines = iter(
        [
            'is_valid_json_lines("[1]")',
            'csv_shape("名前,個数")',
            'parse_query_string("a=1")',
            'to_markdown_table([["名前"]])',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "true" in out
    assert "is_valid_json_lines" in out
    assert "to_markdown_table" in out


def test_cli_e2e_exchange(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'say is_valid_json_lines("[1]");\n'
        'say csv_shape("名前,個数\n卵,2\n");\n'
        'say parse_query_string("a=1");\n',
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
        "AURORA: true\n"
        'AURORA: {"rows": 2, "columns": 2}\n'
        'AURORA: {"a": "1"}\n'
    )
    assert result.stderr == ""
