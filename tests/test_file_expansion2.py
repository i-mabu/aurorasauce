"""Phase 34 ファイル操作の拡充 2 のテスト（#34）。

read_lines / write_lines / append_line / append_lines と、
join_path / path_name / path_folder / path_extension /
path_stem / is_absolute_path を、字句解析から評価・CLI・
対話モードまで通して確認する。相対パスは作業フォルダ基準
なので、テストでは一時フォルダへ移動して実ファイルで検証する。
"""

import os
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
    # 📁 相対パスは作業フォルダ基準。一時フォルダで実行する。
    monkeypatch.chdir(tmp_path)


# 📌 行単位の読み書き
def test_write_and_read_lines_round_trip(capsys, tmp_path):
    out = _run(
        'say write_lines("memo.txt", ["卵", "", "牛乳"]);'
        ' say read_lines("memo.txt");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "", "牛乳"]\n'
        'AURORA: ["卵", "", "牛乳"]\n'
    )
    assert (tmp_path / "memo.txt").read_bytes() == (
        "卵\n\n牛乳\n".encode()
    )


def test_write_empty_lines_makes_empty_file(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵\n", encoding="utf-8")

    out = _run(
        'say write_lines("memo.txt", []); say read_lines("memo.txt");',
        capsys,
    )

    assert out == "AURORA: []\nAURORA: []\n"
    assert (tmp_path / "memo.txt").read_bytes() == b""


def test_read_lines_accepts_crlf_cr_and_no_trailing_newline(
    capsys, tmp_path
):
    (tmp_path / "memo.txt").write_bytes(
        "卵\r\n牛乳\r小麦粉".encode()
    )

    out = _run('say read_lines("memo.txt");', capsys)

    assert out == 'AURORA: ["卵", "牛乳", "小麦粉"]\n'


def test_read_lines_missing_or_folder_or_not_utf8_is_error(
    capsys, tmp_path
):
    (tmp_path / "box").mkdir()
    (tmp_path / "memo.txt").write_bytes(b"\x82\xa0")

    with pytest.raises(RuntimeError, match="ファイルが見つかりません"):
        _run('say read_lines("nai.txt");', capsys)
    with pytest.raises(RuntimeError, match="ディレクトリです"):
        _run('say read_lines("box");', capsys)
    with pytest.raises(RuntimeError, match="UTF-8 ではありません"):
        _run('say read_lines("memo.txt");', capsys)


def test_write_lines_bad_shape_keeps_existing_file(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵\n", encoding="utf-8")

    with pytest.raises(RuntimeError, match="文字列のリスト"):
        _run('write_lines("memo.txt", "牛乳");', capsys)
    with pytest.raises(RuntimeError, match="2 行目は文字列"):
        _run('write_lines("memo.txt", ["牛乳", 2]);', capsys)
    with pytest.raises(RuntimeError, match="2 行目に改行"):
        _run('write_lines("memo.txt", ["牛乳", "塩\nこしょう"]);', capsys)

    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "卵\n"


def test_write_lines_missing_parent_is_error(capsys, tmp_path):
    with pytest.raises(RuntimeError, match="ファイルが見つかりません"):
        _run('write_lines("nai/memo.txt", ["卵"]);', capsys)

    assert not (tmp_path / "nai").exists()


# 📌 行の追記
def test_append_line_creates_and_appends(capsys, tmp_path):
    out = _run(
        'say append_line("memo.txt", "卵");'
        ' say append_line("memo.txt", "");'
        ' say read_lines("memo.txt");',
        capsys,
    )

    assert out == 'AURORA: 卵\nAURORA: \nAURORA: ["卵", ""]\n'
    assert (tmp_path / "memo.txt").read_bytes() == "卵\n\n".encode()


def test_append_lines_adds_separator_after_missing_newline(
    capsys, tmp_path
):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    out = _run(
        'say append_lines("memo.txt", ["牛乳", "小麦粉"]);'
        ' say read_lines("memo.txt");',
        capsys,
    )

    assert out == (
        'AURORA: ["牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
    )


def test_append_lines_after_crlf_does_not_add_blank_line(
    capsys, tmp_path
):
    (tmp_path / "memo.txt").write_bytes("卵\r\n".encode())

    _run('append_line("memo.txt", "牛乳");', capsys)

    assert (tmp_path / "memo.txt").read_bytes() == (
        "卵\r\n牛乳\n".encode()
    )


def test_append_empty_lines_creates_but_does_not_change(
    capsys, tmp_path
):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    out = _run(
        'say append_lines("new.txt", []);'
        ' say append_lines("memo.txt", []);',
        capsys,
    )

    assert out == "AURORA: []\nAURORA: []\n"
    assert (tmp_path / "new.txt").read_bytes() == b""
    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "卵"


def test_append_bad_shape_does_not_create_or_change(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵\n", encoding="utf-8")

    with pytest.raises(RuntimeError, match="行は文字列"):
        _run('append_line("new.txt", 2);', capsys)
    with pytest.raises(RuntimeError, match="行に改行"):
        _run('append_line("memo.txt", "塩\rこしょう");', capsys)
    with pytest.raises(RuntimeError, match="1 行目に改行"):
        _run('append_lines("memo.txt", ["塩\nこしょう"]);', capsys)

    assert not (tmp_path / "new.txt").exists()
    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "卵\n"


def test_append_to_folder_is_error_and_rescuable(capsys, tmp_path):
    (tmp_path / "box").mkdir()

    out = _run(
        'try { append_line("box", "卵"); }'
        ' rescue problem { say problem; }',
        capsys,
    )

    assert "ディレクトリです" in out


def test_returned_lines_are_a_copy(capsys, tmp_path):
    out = _run(
        'add lines = ["卵"];'
        ' add written = write_lines("memo.txt", lines);'
        ' push(written, "牛乳");'
        ' say lines; say read_lines("memo.txt");',
        capsys,
    )

    assert out == 'AURORA: ["卵"]\nAURORA: ["卵"]\n'


# 📌 パス操作
def test_join_path(capsys):
    out = _run(
        'say join_path("journal", "shopping.txt");'
        ' say join_path("journal", "2026", "shopping.txt");'
        ' say join_path("journal/", "shopping.txt");'
        ' say join_path(".", "shopping.txt");',
        capsys,
    )

    assert out == (
        "AURORA: journal/shopping.txt\n"
        "AURORA: journal/2026/shopping.txt\n"
        "AURORA: journal/shopping.txt\n"
        "AURORA: shopping.txt\n"
    )


def test_join_path_rejects_absolute_part_after_first(capsys):
    with pytest.raises(RuntimeError, match="絶対パスにできません"):
        _run('say join_path("journal", "/shopping.txt");', capsys)


def test_path_parts(capsys):
    out = _run(
        'say path_name("journal/shopping.txt");'
        ' say path_folder("journal/shopping.txt");'
        ' say path_folder("shopping.txt");'
        ' say path_extension("journal/shopping.txt");'
        ' say path_stem("journal/shopping.txt");'
        ' say is_absolute_path("journal/shopping.txt");'
        ' say is_absolute_path("/journal/shopping.txt");'
        ' say path_folder("/shopping.txt");',
        capsys,
    )

    assert out == (
        "AURORA: shopping.txt\n"
        "AURORA: journal\n"
        "AURORA: \n"
        "AURORA: txt\n"
        "AURORA: shopping\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: /\n"
    )


def test_path_extension_and_stem_edges(capsys):
    out = _run(
        'say path_extension("archive.tar.gz");'
        ' say path_stem("archive.tar.gz");'
        ' say path_extension(".hidden");'
        ' say path_stem(".hidden");'
        ' say path_extension("memo.");'
        ' say path_stem("memo.");'
        ' say path_extension("memo");'
        ' say path_name("journal/");',
        capsys,
    )

    assert out == (
        "AURORA: gz\n"
        "AURORA: archive.tar\n"
        "AURORA: \n"
        "AURORA: .hidden\n"
        "AURORA: \n"
        "AURORA: memo\n"
        "AURORA: \n"
        "AURORA: journal\n"
    )


def test_path_ops_do_not_require_existence(capsys):
    out = _run(
        'say path_name("nai/memo.txt"); say file_exists("nai/memo.txt");',
        capsys,
    )

    assert out == "AURORA: memo.txt\nAURORA: false\n"


# 📌 引数の誤り・同名レシピ優先
@pytest.mark.parametrize(
    "source",
    [
        'say read_lines("");',
        "say write_lines(1, []);",
        'append_line("", "卵");',
        'append_lines("memo.txt", []); say join_path("", "memo.txt");',
        'say join_path("journal", "");',
        "say path_name(1);",
        'say path_folder("   ");',
        'say path_extension("");',
        "say path_stem(true);",
        'say is_absolute_path("");',
    ],
)
def test_bad_path_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="パスは"):
        _run(source, capsys)


def test_arity_is_checked(capsys):
    with pytest.raises(RuntimeError, match="read_lines の引数は 1 個"):
        _run("read_lines();", capsys)
    with pytest.raises(RuntimeError, match="write_lines の引数は 2 個"):
        _run('write_lines("memo.txt");', capsys)
    with pytest.raises(
        RuntimeError, match="join_path の引数は 2 個以上"
    ):
        _run('say join_path("journal");', capsys)
    with pytest.raises(RuntimeError, match="format の引数は 1 個以上"):
        _run("say format();", capsys)


def test_same_name_recipe_takes_precedence(capsys, tmp_path):
    out = _run(
        'recipe append_line(path, text) { serve "書きません"; }'
        ' say append_line("memo.txt", "卵");'
        ' recipe join_path(a, b) { serve "つなぎません"; }'
        ' say join_path("journal", "memo.txt");',
        capsys,
    )

    assert out == "AURORA: 書きません\nAURORA: つなぎません\n"
    assert not (tmp_path / "memo.txt").exists()


def test_names_are_not_reserved(capsys):
    out = _run("add read_lines = 3; say read_lines;", capsys)

    assert out == "AURORA: 3\n"


# 📌 対話モードと CLI
def test_repl_can_append_and_read_lines(capsys, tmp_path):
    lines = iter(
        [
            'append_line("memo.txt", "卵")',
            'read_lines("memo.txt")',
            'join_path("journal", "memo.txt")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert '"卵"' in out
    assert "journal/memo.txt" in out
    assert (tmp_path / "memo.txt").exists()


def test_cli_e2e_journal(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'make_folder("journal");\n'
        'add path = join_path("journal", "memo.txt");\n'
        'write_lines(path, ["卵"]);\n'
        'append_line(path, "牛乳");\n'
        "say read_lines(path);\n"
        "say path_name(path);\n",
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
        'AURORA: ["卵", "牛乳"]\nAURORA: memo.txt\n'
    )
    assert result.stderr == ""
    assert (tmp_path / "journal" / "memo.txt").exists()
