"""Phase 12 ファイルの読み書きのテスト（#12）。

read_file / write_file / append_file / file_exists を、字句解析から
評価・CLI・対話モードまで通して確認する。相対パスは作業フォルダ
基準なので、テストでは一時フォルダへ移動して実ファイルで検証する。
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


# 📌 書く・読む・追記する
def test_write_then_read_round_trip(capsys, tmp_path):
    out = _run(
        'write_file("memo.txt", "卵 2個"); say read_file("memo.txt");',
        capsys,
    )

    assert out == "AURORA: 卵 2個\n"
    assert (tmp_path / "memo.txt").read_bytes() == "卵 2個".encode()


def test_write_overwrites_and_returns_text(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("古い内容です", encoding="utf-8")

    out = _run('say write_file("memo.txt", "新しい");', capsys)

    assert out == "AURORA: 新しい\n"
    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "新しい"


def test_append_adds_to_end_and_creates(capsys, tmp_path):
    out = _run(
        'append_file("memo.txt", "卵");'
        ' say append_file("memo.txt", "と牛乳");'
        ' say read_file("memo.txt");',
        capsys,
    )

    assert out == "AURORA: と牛乳\nAURORA: 卵と牛乳\n"
    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "卵と牛乳"


def test_newlines_are_preserved_as_written(capsys, tmp_path):
    # 📁 改行変換はしない。CRLF もそのまま読み戻せる。
    (tmp_path / "memo.txt").write_bytes("卵\r\n牛乳\n".encode())

    out = _run('say count(read_file("memo.txt"));', capsys)

    assert out == "AURORA: 6\n"


def test_absolute_path_is_allowed(capsys, tmp_path):
    target = tmp_path / "sub" / "memo.txt"
    target.parent.mkdir()

    out = _run(
        f'write_file("{target}", "絶対パス");'
        f' say read_file("{target}");',
        capsys,
    )

    assert out == "AURORA: 絶対パス\n"


def test_relative_path_uses_working_folder_not_source(capsys, tmp_path):
    # 📁 import と違い、データファイルは作業フォルダ基準。
    source_dir = tmp_path / "recipes"
    source_dir.mkdir()
    main = source_dir / "main.asl"
    source = 'write_file("memo.txt", "作業フォルダ");'
    main.write_text(source, encoding="utf-8")

    Evaluator(source_path=main).evaluate(_parse(source))
    capsys.readouterr()

    assert (tmp_path / "memo.txt").exists()
    assert not (source_dir / "memo.txt").exists()


# 📌 存在確認
def test_file_exists(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")
    (tmp_path / "folder").mkdir()

    out = _run(
        'say file_exists("memo.txt");'
        ' say file_exists("nai.txt");'
        ' say file_exists("folder");',
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\nAURORA: false\n"


# 📌 エラー（行番号付き日本語、try / rescue で受け止められる）
def test_missing_file_is_japanese_error(capsys):
    with pytest.raises(
        RuntimeError, match=r"line 1: ファイルが見つかりません: nai\.txt"
    ):
        _run('say read_file("nai.txt");', capsys)


def test_missing_file_can_be_rescued(capsys):
    out = _run(
        'try { say read_file("nai.txt"); }'
        ' rescue problem { say problem; }'
        ' say "続けられます";',
        capsys,
    )

    assert out == (
        "AURORA: line 1: ファイルが見つかりません: nai.txt\n"
        "AURORA: 続けられます\n"
    )


def test_directory_is_error_for_read_and_write(capsys, tmp_path):
    (tmp_path / "folder").mkdir()

    with pytest.raises(RuntimeError, match="ディレクトリです"):
        _run('say read_file("folder");', capsys)
    with pytest.raises(RuntimeError, match="ディレクトリです"):
        _run('write_file("folder", "卵");', capsys)


def test_missing_parent_folder_is_error_and_not_created(capsys, tmp_path):
    with pytest.raises(RuntimeError, match="ファイルが見つかりません"):
        _run('write_file("nai/memo.txt", "卵");', capsys)

    assert not (tmp_path / "nai").exists()


def test_path_through_a_file_is_error(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    with pytest.raises(RuntimeError, match="途中のフォルダがありません"):
        _run('say read_file("memo.txt/child.txt");', capsys)


def test_non_utf8_file_is_error(capsys, tmp_path):
    (tmp_path / "memo.txt").write_bytes(b"\x82\xa0\x82\xa2")

    with pytest.raises(RuntimeError, match="UTF-8 ではありません"):
        _run('say read_file("memo.txt");', capsys)


@pytest.mark.parametrize(
    "source",
    [
        'say read_file("");',
        'say read_file("   ");',
        "say read_file(1);",
        "say read_file(true);",
        'say file_exists("");',
    ],
)
def test_bad_path_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="パスは"):
        _run(source, capsys)


def test_non_string_content_is_error_and_keeps_file(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("大事な内容", encoding="utf-8")

    with pytest.raises(RuntimeError, match="内容は文字列で"):
        _run('write_file("memo.txt", 100);', capsys)

    # 📁 型の誤りで既存の内容は消えない。
    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "大事な内容"


def test_arity_is_checked(capsys):
    with pytest.raises(RuntimeError, match="read_file の引数は 1 個"):
        _run("say read_file();", capsys)
    with pytest.raises(RuntimeError, match="write_file の引数は 2 個"):
        _run('write_file("memo.txt");', capsys)


def test_same_name_recipe_takes_precedence(capsys, tmp_path):
    out = _run(
        "recipe read_file(path) { serve \"自前の読み方\"; }"
        ' say read_file("nai.txt");',
        capsys,
    )

    assert out == "AURORA: 自前の読み方\n"
    assert not (tmp_path / "nai.txt").exists()


def test_names_are_not_reserved(capsys):
    out = _run("add read_file = 3; say read_file;", capsys)

    assert out == "AURORA: 3\n"


# 📌 対話モードと CLI
def test_repl_can_read_and_write(capsys, tmp_path):
    lines = iter(
        [
            'write_file("memo.txt", "対話で書いた")',
            'read_file("memo.txt")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "対話で書いた" in out
    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "対話で書いた"


def test_cli_e2e_write_and_read(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'write_file("memo.txt", "卵 2個");\n'
        'append_file("memo.txt", "と牛乳");\n'
        'say read_file("memo.txt");\n',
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
    assert result.stdout == "AURORA: 卵 2個と牛乳\n"
    assert result.stderr == ""
    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "卵 2個と牛乳"


def test_cli_missing_file_is_japanese_error(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text('say read_file("nai.txt");\n', encoding="utf-8")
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

    assert result.returncode == 1
    assert "ファイルが見つかりません: nai.txt" in result.stderr
    assert "Traceback" not in result.stderr
