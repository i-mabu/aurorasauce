"""Phase 73 ファイルとパスの拡充 5 のテスト（#73）。

is_valid_file_name / is_readable_path / is_writable_path /
ensure_extension / remove_extension / with_path_stem /
expand_home_path / current_folder / home_folder /
list_files_with_extension / count_entries / oldest_file /
smallest_file を、字句解析から評価・CLI・対話モードまで
通して確認する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.evaluator import AslRuntimeError, Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 名前の検証
def test_is_valid_file_name(capsys):
    out = _run(
        'say is_valid_file_name("memo.txt");'
        'say is_valid_file_name(".hidden");'
        'say is_valid_file_name("");'
        'say is_valid_file_name(".");'
        'say is_valid_file_name("..");'
        'say is_valid_file_name("journal/memo.txt");'
        'say is_valid_file_name("memo.txt ");'
        'say is_valid_file_name("memo.");'
        'say is_valid_file_name("memo?.txt");'
        'say is_valid_file_name("CON.txt");'
        'say is_valid_file_name("com1");'
        'say is_valid_file_name("console.txt");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


# 📌 拡張子と名前の変換
def test_extension_and_stem_conversion(capsys):
    out = _run(
        'say ensure_extension("journal/memo", "txt");'
        'say ensure_extension("memo.txt", ".txt");'
        'say ensure_extension("memo.md", "txt");'
        'say ensure_extension(".hidden", "txt");'
        'say ensure_extension("memo.", "txt");'
        'say remove_extension("archive.tar.gz");'
        'say remove_extension("journal/memo.txt");'
        'say remove_extension(".hidden");'
        'say remove_extension("memo");'
        'say remove_extension("memo.");'
        'say with_path_stem("journal/memo.txt", "note");'
        'say with_path_stem("archive.tar.gz", "backup");'
        'say with_path_stem(".hidden", "shown");'
        'say with_path_stem("/memo.txt", "note");',
        capsys,
    )

    assert out == (
        "AURORA: journal/memo.txt\n"
        "AURORA: memo.txt\n"
        "AURORA: memo.md.txt\n"
        "AURORA: .hidden.txt\n"
        "AURORA: memo.txt\n"
        "AURORA: archive.tar\n"
        "AURORA: journal/memo\n"
        "AURORA: .hidden\n"
        "AURORA: memo\n"
        "AURORA: memo\n"
        "AURORA: journal/note.txt\n"
        "AURORA: backup.gz\n"
        "AURORA: shown\n"
        "AURORA: /note.txt\n"
    )


# 📌 ホームの展開とフォルダの取得
def test_expand_home_and_folders(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    home = Path.home()

    out = _run(
        'say expand_home_path("~");'
        'say expand_home_path("~/memo.txt");'
        'say expand_home_path("journal/memo.txt");'
        "say current_folder();"
        "say home_folder();",
        capsys,
    )

    assert out == (
        f"AURORA: {home.as_posix()}\n"
        f"AURORA: {home.as_posix()}/memo.txt\n"
        "AURORA: journal/memo.txt\n"
        f"AURORA: {tmp_path.as_posix()}\n"
        f"AURORA: {home.as_posix()}\n"
    )


# 📌 読み書き可否と一覧・件数・選択
def test_access_listing_count_and_selection(
    capsys, tmp_path, monkeypatch
):
    (tmp_path / "old.txt").write_text("12345", encoding="utf-8")
    (tmp_path / "new.txt").write_text("12", encoding="utf-8")
    (tmp_path / "same.txt").write_text("12", encoding="utf-8")
    (tmp_path / "note.md").write_text("note", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "link.txt").symlink_to(tmp_path / "new.txt")
    os.utime(tmp_path / "old.txt", (1000, 1000))
    os.utime(tmp_path / "same.txt", (1000, 1000))
    os.utime(tmp_path / "new.txt", (2000, 2000))
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say is_readable_path("{tmp_path}/old.txt");'
        f'say is_writable_path("{tmp_path}/old.txt");'
        f'say is_readable_path("{tmp_path}/no_such");'
        f'say is_writable_path("{tmp_path}/no_such");'
        f'say list_files_with_extension("{tmp_path}", "txt");'
        f'say list_files_with_extension("{tmp_path}", ".md");'
        f'say list_files_with_extension("{tmp_path}", "TXT");'
        f'say count_entries("{tmp_path}");'
        "say count_entries();"
        f'say count_entries("{empty}");'
        f'say oldest_file("{tmp_path}");'
        f'say smallest_file("{tmp_path}");'
        f'say oldest_file("{empty}");'
        f'say smallest_file("{empty}");',
        capsys,
    )

    # 📁 古さ・小ささの同点は名前の小さい方。
    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        'AURORA: ["new.txt", "old.txt", "same.txt"]\n'
        'AURORA: ["note.md"]\n'
        "AURORA: []\n"
        "AURORA: 7\n"
        "AURORA: 7\n"
        "AURORA: 0\n"
        "AURORA: old.txt\n"
        "AURORA: new.txt\n"
        "AURORA: None\n"
        "AURORA: None\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        "say is_valid_file_name(1);",
        "say is_readable_path(1);",
        'say is_writable_path("");',
        'say ensure_extension("memo", "");',
        'say ensure_extension("memo", "tar.gz");',
        'say ensure_extension("/", "txt");',
        'say ensure_extension("memo", 1);',
        'say remove_extension("..");',
        'say with_path_stem("memo.txt", "");',
        'say with_path_stem("memo.txt", "a/b");',
        'say with_path_stem("memo.txt", 1);',
        'say expand_home_path("~someone/memo.txt");',
        "say expand_home_path(1);",
        'say list_files_with_extension("no_such_folder_xyz", "txt");',
        'say list_files_with_extension(".", "");',
        "say count_entries(1);",
        'say oldest_file("no_such_folder_xyz");',
        'say smallest_file("no_such_folder_xyz");',
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_listing_of_file_is_error(tmp_path):
    target = tmp_path / "memo.txt"
    target.write_text("memo", encoding="utf-8")

    with pytest.raises(AslRuntimeError, match="フォルダではありません"):
        Evaluator().evaluate(
            _parse(f'say list_files_with_extension("{target}", "txt");')
        )
    with pytest.raises(AslRuntimeError, match="フォルダではありません"):
        Evaluator().evaluate(_parse(f'say count_entries("{target}");'))
    with pytest.raises(AslRuntimeError, match="フォルダではありません"):
        Evaluator().evaluate(_parse(f'say oldest_file("{target}");'))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say ensure_extension("memo", "");'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe remove_extension(path) { serve "自前"; }'
        'say remove_extension("memo.txt");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_filing_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "filing.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 拡張子が必要です\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion6(capsys):
    out = _run_repl(
        ':help\nsay remove_extension("memo.txt");\n:quit\n',
        capsys,
    )

    assert "is_valid_file_name" in out
    assert "AURORA: memo\n" in out
