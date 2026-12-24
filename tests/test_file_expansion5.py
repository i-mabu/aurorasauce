"""Phase 62 ファイルとパスの拡充 4 のテスト（#62）。

absolute_path / split_path / with_path_folder /
add_path_prefix / is_path_root / list_folders /
list_regular_files / is_empty_folder / is_empty_file /
is_symlink_path / read_link / newest_file / largest_file を、
字句解析から評価・CLI・対話モードまで通して確認する。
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


# 📌 パス文字列の絶対化と分解
def test_absolute_and_split_path(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    out = _run(
        'say absolute_path("journal/../memo.txt");'
        'say absolute_path("/journal/./memo.txt");'
        'say split_path("journal/2026/memo.txt");'
        'say split_path("memo.txt");'
        'say split_path("/memo.txt");'
        'say split_path("/");'
        'say is_path_root("/");'
        'say is_path_root("/journal");'
        'say is_path_root(".");'
        'say is_path_root("journal/..");',
        capsys,
    )

    assert out == (
        f"AURORA: {tmp_path.as_posix()}/memo.txt\n"
        "AURORA: /journal/memo.txt\n"
        'AURORA: ["journal/2026", "memo.txt"]\n'
        'AURORA: ["", "memo.txt"]\n'
        'AURORA: ["/", "memo.txt"]\n'
        'AURORA: ["/", ""]\n'
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 置き場所と名前の付け替え
def test_with_path_folder_and_add_path_prefix(capsys):
    out = _run(
        'say with_path_folder("journal/memo.txt", "archive/2026");'
        'say with_path_folder("journal/memo.txt", ".");'
        'say with_path_folder("memo.txt", "/archive");'
        'say add_path_prefix("journal/memo.txt", "old_");'
        'say add_path_prefix("archive.tar.gz", "old_");'
        'say add_path_prefix(".hidden", "old_");'
        'say add_path_prefix("/memo.txt", "old_");',
        capsys,
    )

    assert out == (
        "AURORA: archive/2026/memo.txt\n"
        "AURORA: memo.txt\n"
        "AURORA: /archive/memo.txt\n"
        "AURORA: journal/old_memo.txt\n"
        "AURORA: old_archive.tar.gz\n"
        "AURORA: old_.hidden\n"
        "AURORA: /old_memo.txt\n"
    )


# 📌 種類別の一覧と空・リンクの判定
def test_list_by_kind_and_predicates(capsys, tmp_path, monkeypatch):
    (tmp_path / "journal").mkdir()
    (tmp_path / "pantry").mkdir()
    (tmp_path / "empty_folder").mkdir()
    (tmp_path / "memo.txt").write_text("memo", encoding="utf-8")
    (tmp_path / "empty.txt").write_text("", encoding="utf-8")
    (tmp_path / "note.md").write_text("note", encoding="utf-8")
    (tmp_path / "link.txt").symlink_to(tmp_path / "memo.txt")
    (tmp_path / "folder_link").symlink_to(
        tmp_path / "journal", target_is_directory=True
    )
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say list_folders("{tmp_path.as_posix()}");'
        f'say list_regular_files("{tmp_path.as_posix()}");'
        "say list_folders();"
        "say list_regular_files();"
        f'say is_empty_folder("{tmp_path.as_posix()}/empty_folder");'
        f'say is_empty_folder("{tmp_path}");'
        f'say is_empty_folder("{tmp_path.as_posix()}/memo.txt");'
        f'say is_empty_folder("{tmp_path.as_posix()}/no_such");'
        f'say is_empty_file("{tmp_path.as_posix()}/empty.txt");'
        f'say is_empty_file("{tmp_path.as_posix()}/memo.txt");'
        f'say is_empty_file("{tmp_path.as_posix()}/link.txt");'
        f'say is_empty_file("{tmp_path.as_posix()}/no_such");'
        f'say is_symlink_path("{tmp_path.as_posix()}/link.txt");'
        f'say is_symlink_path("{tmp_path.as_posix()}/memo.txt");'
        f'say is_symlink_path("{tmp_path.as_posix()}/no_such");'
        f'say read_link("{tmp_path.as_posix()}/link.txt");',
        capsys,
    )

    assert out == (
        'AURORA: ["empty_folder", "journal", "pantry"]\n'
        'AURORA: ["empty.txt", "memo.txt", "note.md"]\n'
        'AURORA: ["empty_folder", "journal", "pantry"]\n'
        'AURORA: ["empty.txt", "memo.txt", "note.md"]\n'
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        f"AURORA: {tmp_path.as_posix()}/memo.txt\n"
    )


# 📌 新しい・大きいファイルの選択
def test_newest_and_largest_file(capsys, tmp_path):
    (tmp_path / "old.txt").write_text("12345", encoding="utf-8")
    (tmp_path / "new.txt").write_text("12", encoding="utf-8")
    (tmp_path / "same.txt").write_text("12345", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "inner.txt").write_text(
        "123456789", encoding="utf-8"
    )
    (tmp_path / "link.txt").symlink_to(tmp_path / "new.txt")
    os.utime(tmp_path / "old.txt", (1000, 1000))
    os.utime(tmp_path / "same.txt", (1000, 1000))
    os.utime(tmp_path / "new.txt", (2000, 2000))
    empty = tmp_path / "empty"
    empty.mkdir()

    out = _run(
        f'say newest_file("{tmp_path}");'
        f'say largest_file("{tmp_path}");'
        f'say newest_file("{empty}");'
        f'say largest_file("{empty}");',
        capsys,
    )

    # 📁 大きさの同点は名前の小さい方（old.txt と same.txt）。
    assert out == (
        "AURORA: new.txt\n"
        "AURORA: old.txt\n"
        "AURORA: None\n"
        "AURORA: None\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        "say absolute_path(1);",
        'say split_path("");',
        'say with_path_folder("memo.txt", "");',
        'say with_path_folder("/", "archive");',
        'say with_path_folder("memo.txt", 1);',
        'say add_path_prefix("memo.txt", "");',
        'say add_path_prefix("memo.txt", "old/");',
        'say add_path_prefix("..", "old_");',
        'say add_path_prefix("memo.txt", 1);',
        "say is_path_root(1);",
        "say list_folders(1);",
        'say list_regular_files("no_such_folder_xyz");',
        "say is_empty_folder(1);",
        'say is_empty_file("");',
        "say is_symlink_path(true);",
        'say read_link("no_such_file_xyz");',
        'say newest_file("no_such_folder_xyz");',
        'say largest_file("no_such_folder_xyz");',
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_read_link_of_regular_file_is_error(tmp_path):
    target = tmp_path / "memo.txt"
    target.write_text("memo", encoding="utf-8")

    with pytest.raises(AslRuntimeError, match="リンクではありません"):
        Evaluator().evaluate(_parse(f'say read_link("{target}");'))


def test_list_of_file_is_error(tmp_path):
    target = tmp_path / "memo.txt"
    target.write_text("memo", encoding="utf-8")

    with pytest.raises(AslRuntimeError, match="フォルダではありません"):
        Evaluator().evaluate(_parse(f'say list_folders("{target}");'))
    with pytest.raises(AslRuntimeError, match="フォルダではありません"):
        Evaluator().evaluate(_parse(f'say newest_file("{target}");'))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say add_path_prefix("memo.txt", "old/");'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe split_path(path) { serve "自前"; }'
        'say split_path("journal/memo.txt");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_labeling_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "labeling.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: リンクではありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion5(capsys):
    out = _run_repl(
        ':help\nsay split_path("journal/memo.txt");\n:quit\n',
        capsys,
    )

    assert "absolute_path" in out
    assert 'AURORA: ["journal", "memo.txt"]\n' in out
