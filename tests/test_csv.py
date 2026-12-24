"""Phase 26 CSV の読み書きのテスト（#26）。

parse_csv / to_csv（行のリスト）と parse_csv_records /
to_csv_records（見出し行付きの辞書のリスト）を、字句解析から
評価・CLI・対話モードまで通して確認する。文字列リテラルには
引用符を書けないため、引用符を含む CSV はファイル経由か
to_csv の往復で用意する。
"""

import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import run_repl
from asl.evaluator import Evaluator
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
    # 📊 CSV ファイルを置く作業フォルダは一時フォルダにする。
    monkeypatch.chdir(tmp_path)


# 📌 CSV 文字列を行のリストにする
def test_parse_csv_rows_are_strings(capsys):
    out = _run(
        'add rows = parse_csv("卵,2\n牛乳,1\n");'
        " say rows; say rows[0][1];"
        ' say number(rows[0][1]) + number(rows[1][1]);',
        capsys,
    )

    assert out == (
        'AURORA: [["卵", "2"], ["牛乳", "1"]]\n'
        "AURORA: 2\n"
        "AURORA: 3\n"
    )


def test_parse_csv_without_trailing_newline_and_empty_fields(capsys):
    out = _run('say parse_csv("卵,,牛乳");', capsys)

    assert out == 'AURORA: [["卵", "", "牛乳"]]\n'


def test_parse_csv_empty_and_blank_lines(capsys):
    out = _run(
        'say parse_csv(""); say parse_csv("\n\n");'
        ' say parse_csv("卵,2\n\n牛乳,1\n");',
        capsys,
    )

    assert out == (
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: [["卵", "2"], ["牛乳", "1"]]\n'
    )


def test_parse_csv_crlf_cr_and_bom(capsys, tmp_path):
    (tmp_path / "stock.csv").write_bytes(
        "﻿名前,個数\r\n卵,2\r牛乳,1\r\n".encode()
    )

    out = _run(
        'say parse_csv(read_file("stock.csv"));',
        capsys,
    )

    assert out == 'AURORA: [["名前", "個数"], ["卵", "2"], ["牛乳", "1"]]\n'


def test_parse_csv_quoted_comma_quote_and_newline(capsys, tmp_path):
    (tmp_path / "memo.csv").write_bytes(
        (
            '名前,メモ\n卵,"冷蔵庫, 上段"\n'
            '牛乳,"彼は""新鮮""と言った"\n'
            '砂糖,"1行目\n2行目"\n'
        ).encode("utf-8")
    )

    out = _run(
        'add rows = parse_csv(read_file("memo.csv"));'
        " say rows[1][1]; say rows[2][1]; say rows[3][1];",
        capsys,
    )

    assert out == (
        "AURORA: 冷蔵庫, 上段\n"
        'AURORA: 彼は"新鮮"と言った\n'
        "AURORA: 1行目\n2行目\n"
    )


def test_parse_csv_preserves_spaces(capsys):
    out = _run('say parse_csv(" 卵 , 2 ");', capsys)

    assert out == 'AURORA: [[" 卵 ", " 2 "]]\n'


def test_parse_csv_single_empty_field(capsys, tmp_path):
    (tmp_path / "empty.csv").write_text('""\n', encoding="utf-8")

    out = _run('say parse_csv(read_file("empty.csv"));', capsys)

    assert out == 'AURORA: [[""]]\n'


# 📌 見出し行付きで辞書のリストにする
def test_parse_csv_records(capsys):
    out = _run(
        'add records = parse_csv_records("名前,個数\n卵,2\n牛乳,1\n");'
        ' say records; say records[0]["名前"];'
        ' say number(records[1]["個数"]) * 50;',
        capsys,
    )

    assert out == (
        'AURORA: [{"名前": "卵", "個数": "2"}, '
        '{"名前": "牛乳", "個数": "1"}]\n'
        "AURORA: 卵\n"
        "AURORA: 50\n"
    )


def test_parse_csv_records_header_only_and_empty(capsys):
    out = _run(
        'say parse_csv_records("名前,個数\n");'
        ' say parse_csv_records("");',
        capsys,
    )

    assert out == "AURORA: []\nAURORA: []\n"


def test_parse_csv_records_duplicate_header_is_error(capsys):
    out = _run(
        'try { say parse_csv_records("名前,名前\n卵,牛乳\n"); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert out == (
        "AURORA: line 1: CSV の見出し '名前' が重なっています"
        "（CSV の 1 行目）\n"
    )


def test_parse_csv_records_empty_header_is_error(capsys):
    with pytest.raises(RuntimeError, match="見出しは空にできません"):
        _run('say parse_csv_records("名前,\n卵,2\n");', capsys)


# 📌 行のリストを CSV 文字列にする
def test_to_csv_rows(capsys):
    out = _run(
        'say to_csv([["名前", "個数"], ["卵", 2], ["牛乳", 1.5],'
        ' ["甘い", true]]);',
        capsys,
    )

    assert out == (
        "AURORA: 名前,個数\n卵,2\n牛乳,1.5\n甘い,true\n\n"
    )


def test_to_csv_quotes_special_fields(capsys):
    out = _run(
        'add rows = [["冷蔵庫, 上段", " 卵 ", "1行目\n2行目"],'
        ' ["", "牛乳", "砂糖"]];'
        " say parse_csv(to_csv(rows)) == rows;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_to_csv_empty_and_single_empty_field(capsys):
    out = _run(
        'say count(to_csv([]));'
        ' say parse_csv(to_csv([[""]]));',
        capsys,
    )

    assert out == 'AURORA: 0\nAURORA: [[""]]\n'


def test_csv_round_trip_through_file(capsys, tmp_path):
    out = _run(
        'add rows = [["名前", "メモ"], ["卵", "冷蔵庫, 上段"]];'
        ' write_file("stock.csv", to_csv(rows));'
        ' say parse_csv(read_file("stock.csv")) == rows;',
        capsys,
    )

    assert out == "AURORA: true\n"
    assert (tmp_path / "stock.csv").read_text(encoding="utf-8") == (
        '名前,メモ\n卵,"冷蔵庫, 上段"\n'
    )


# 📌 辞書のリストを見出し行付きの CSV 文字列にする
def test_to_csv_records(capsys):
    out = _run(
        'say to_csv_records([{"名前": "卵", "個数": 2},'
        ' {"名前": "牛乳", "個数": 1}]);',
        capsys,
    )

    assert out == "AURORA: 名前,個数\n卵,2\n牛乳,1\n\n"


def test_to_csv_records_union_of_keys_and_missing(capsys):
    out = _run(
        'add records = [{"名前": "卵", "個数": 2},'
        ' {"名前": "牛乳", "置き場": "冷蔵庫"}];'
        " say to_csv_records(records);"
        " say parse_csv_records(to_csv_records(records));",
        capsys,
    )

    assert out == (
        "AURORA: 名前,個数,置き場\n卵,2,\n牛乳,,冷蔵庫\n\n"
        'AURORA: [{"名前": "卵", "個数": "2", "置き場": ""}, '
        '{"名前": "牛乳", "個数": "", "置き場": "冷蔵庫"}]\n'
    )


def test_to_csv_records_empty(capsys):
    out = _run("say count(to_csv_records([]));", capsys)

    assert out == "AURORA: 0\n"


# 📌 形の違う CSV・書けない値
def test_parse_csv_ragged_rows_is_error_with_csv_line(capsys):
    out = _run(
        'try { say parse_csv("名前,個数\n卵\n"); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert out == (
        "AURORA: line 1: CSV として読めません"
        "（CSV の 2 行目は 1 列ですが、最初の行は 2 列です）\n"
    )


def test_parse_csv_unterminated_quote_is_error(capsys, tmp_path):
    (tmp_path / "broken.csv").write_text(
        '名前,メモ\n卵,"冷蔵庫\n', encoding="utf-8"
    )

    with pytest.raises(RuntimeError, match="CSV として読めません"):
        _run('say parse_csv(read_file("broken.csv"));', capsys)


def test_parse_csv_stray_quote_is_error(capsys, tmp_path):
    (tmp_path / "broken.csv").write_text(
        '名前,メモ\n"卵"牛乳,2\n', encoding="utf-8"
    )

    with pytest.raises(RuntimeError, match="CSV として読めません"):
        _run('say parse_csv(read_file("broken.csv"));', capsys)


@pytest.mark.parametrize(
    "source",
    [
        "say parse_csv(2);",
        "say parse_csv_records([1]);",
        'say to_csv("卵,2");',
        'say to_csv_records("名前\n卵\n");',
    ],
)
def test_csv_builtin_argument_types(source, capsys):
    with pytest.raises(RuntimeError, match="渡せるのは"):
        _run(source, capsys)


@pytest.mark.parametrize(
    "source, message",
    [
        ('say to_csv(["卵"]);', "1 行目はリストで書いてください"),
        ("say to_csv([[]]);", "空のリストにできません"),
        (
            'say to_csv([["卵", 2], ["牛乳"]]);',
            "2 行目は 1 列ですが、最初の行は 2 列です",
        ),
        (
            'say to_csv([[["卵"]]]);',
            "書けるのは文字列か数値か真偽値だけです",
        ),
        (
            'say to_csv([[{"名前": "卵"}]]);',
            "書けるのは文字列か数値か真偽値だけです",
        ),
        ('say to_csv_records(["卵"]);', "1 件目は辞書で書いてください"),
        ("say to_csv_records([{}]);", "見出しになるキーがありません"),
        (
            'say to_csv_records([{"": "卵"}]);',
            "見出しになるキーは空にできません",
        ),
        (
            'say to_csv_records([{"材料": ["卵"]}]);',
            "書けるのは文字列か数値か真偽値だけです",
        ),
    ],
)
def test_to_csv_invalid_values(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(source, capsys)


def test_to_csv_huge_integer_is_error(capsys):
    with pytest.raises(RuntimeError, match="大きすぎて CSV にできません"):
        _run("say to_csv([[power(10, 5000)]]);", capsys)


def test_csv_same_name_recipe_wins(capsys):
    out = _run(
        'recipe parse_csv(text) { serve "自前"; }'
        ' say parse_csv("卵,2");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


@pytest.mark.parametrize(
    "source",
    [
        "say parse_csv();",
        'say parse_csv("卵", ";", "牛乳");',
        "say to_csv();",
        "say parse_csv_records();",
        'say to_csv_records([], ";", []);',
    ],
)
def test_csv_builtin_arity(source, capsys):
    # 📊 Phase 41 で区切り文字の引数が増え、引数は 1 個か 2 個。
    with pytest.raises(RuntimeError, match="引数は 1 個か 2 個ですが"):
        _run(source, capsys)


# 📌 CLI・対話モード
def test_cli_reports_csv_error_in_japanese(tmp_path):
    program = tmp_path / "broken.asl"
    program.write_text('say parse_csv("名前,個数\n卵\n");\n', encoding="utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert "CSV として読めません" in result.stderr
    assert "Traceback" not in result.stderr


def test_repl_can_use_csv(capsys):
    lines = iter(
        [
            'to_csv_records([{"名前": "卵", "個数": 2}])',
            'parse_csv("卵,2")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "名前,個数\n卵,2" in out
    assert '[["卵", "2"]]' in out
