"""Phase 95 ファイルとパスの拡充 7 のテスト（#95）。

is_regular_file / is_regular_folder / is_newer_file /
is_larger_file / has_same_extension / has_same_folder /
parent_path / insert_path_part / remove_path_part /
replace_path_part / count_hidden_entries / count_symlinks /
total_file_size を、字句解析から評価・CLI・対話モードまで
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


# 📌 拡張子・置き場所の一致と親フォルダ
def test_same_extension_folder_and_parent(capsys):
    out = _run(
        'say has_same_extension("journal/memo.txt", "notes/list.txt");'
        'say has_same_extension("journal/memo.txt", "list.TXT");'
        'say has_same_extension("memo", "list");'
        'say has_same_extension(".hidden", "memo");'
        'say has_same_folder("journal/memo.txt", "journal/list.txt");'
        'say has_same_folder("./journal/memo.txt", "journal/list.txt");'
        'say has_same_folder("memo.txt", "./list.txt");'
        'say has_same_folder("/journal/memo.txt", "journal/list.txt");'
        'say parent_path("journal/2026/memo.txt");'
        'say parent_path("memo.txt");'
        'say parent_path(".");'
        'say parent_path("/memo.txt");'
        'say parent_path("/");'
        'say parent_path("journal/../memo.txt");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: journal/2026\n"
        "AURORA: .\n"
        "AURORA: .\n"
        "AURORA: /\n"
        "AURORA: /\n"
        "AURORA: .\n"
    )


# 📌 部分の差し込み・取り除き・付け替え
def test_insert_remove_replace_path_part(capsys):
    out = _run(
        'say insert_path_part("journal/memo.txt", 0, "notes");'
        'say insert_path_part("journal/memo.txt", 1, "2026");'
        'say insert_path_part("journal/memo.txt", 2, "copy.txt");'
        'say insert_path_part(".", 0, "memo.txt");'
        'say insert_path_part("/memo.txt", 0, "journal");'
        'say insert_path_part("journal/./memo.txt", 1, "2026");'
        'say remove_path_part("journal/2026/memo.txt", 1);'
        'say remove_path_part("memo.txt", 0);'
        'say remove_path_part("/memo.txt", 0);'
        'say replace_path_part("journal/memo.txt", 0, "notes");'
        'say replace_path_part("/journal/memo.txt", 1, "list.txt");'
        'say replace_path_part("journal/memo.txt", 1.0, ".hidden");',
        capsys,
    )

    assert out == (
        "AURORA: notes/journal/memo.txt\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: journal/memo.txt/copy.txt\n"
        "AURORA: memo.txt\n"
        "AURORA: /journal/memo.txt\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: journal/memo.txt\n"
        "AURORA: .\n"
        "AURORA: /\n"
        "AURORA: notes/memo.txt\n"
        "AURORA: /journal/list.txt\n"
        "AURORA: journal/.hidden\n"
    )


# 📌 通常のファイル・フォルダの判定と比較
def test_regular_and_file_comparison(capsys, tmp_path, monkeypatch):
    old = tmp_path / "old.txt"
    old.write_text("old", encoding="utf-8")
    new = tmp_path / "new.txt"
    new.write_text("newer and larger", encoding="utf-8")
    os.utime(old, (1_700_000_000, 1_700_000_000))
    os.utime(new, (1_700_000_100, 1_700_000_100))
    folder = tmp_path / "sub"
    folder.mkdir()
    file_link = tmp_path / "file_link.txt"
    file_link.symlink_to(new)
    folder_link = tmp_path / "folder_link"
    folder_link.symlink_to(folder, target_is_directory=True)
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say is_regular_file("{new}");'
        f'say is_regular_file("{file_link}");'
        f'say is_regular_file("{folder}");'
        f'say is_regular_file("{tmp_path}/no_such.txt");'
        f'say is_regular_folder("{folder}");'
        f'say is_regular_folder("{folder_link}");'
        f'say is_regular_folder("{new}");'
        f'say is_regular_folder("{tmp_path}/no_such");'
        f'say is_newer_file("{new}", "{old}");'
        f'say is_newer_file("{old}", "{new}");'
        f'say is_newer_file("{new}", "{new}");'
        f'say is_newer_file("{file_link}", "{old}");'
        f'say is_larger_file("{new}", "{old}");'
        f'say is_larger_file("{old}", "{new}");'
        f'say is_larger_file("{new}", "{new}");',
        capsys,
    )

    assert out == (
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
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 隠しものとリンクの件数、直下の大きさの合計
def test_counts_and_total_file_size(capsys, tmp_path, monkeypatch):
    (tmp_path / "a.txt").write_text("aaa", encoding="utf-8")
    (tmp_path / ".hidden").write_text("bb", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "nested.txt").write_text("nested!", encoding="utf-8")
    (tmp_path / ".config").mkdir()
    (tmp_path / "link.txt").symlink_to(tmp_path / "a.txt")
    (tmp_path / "broken").symlink_to(tmp_path / "no_such")
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say count_hidden_entries("{tmp_path}");'
        "say count_hidden_entries();"
        f'say count_symlinks("{tmp_path}");'
        "say count_symlinks();"
        f'say total_file_size("{tmp_path}");'
        "say total_file_size();"
        f'say count_hidden_entries("{empty}");'
        f'say count_symlinks("{empty}");'
        f'say total_file_size("{empty}");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 5\n"
        "AURORA: 5\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        "say is_regular_file(1);",
        'say is_regular_folder("");',
        'say is_newer_file("memo.txt", 1);',
        'say is_larger_file("no_such_a.txt", "no_such_b.txt");',
        'say has_same_extension("memo.txt", 1);',
        'say has_same_folder(1, "memo.txt");',
        "say parent_path(1);",
        'say insert_path_part("journal/memo.txt", 3, "2026");',
        'say insert_path_part("journal/memo.txt", -1, "2026");',
        'say insert_path_part("journal/memo.txt", 1.5, "2026");',
        'say insert_path_part("journal/memo.txt", true, "2026");',
        'say insert_path_part("journal/memo.txt", 1, "a/b");',
        'say insert_path_part("journal/memo.txt", 1, "..");',
        'say insert_path_part("journal/memo.txt", 1, 2026);',
        'say remove_path_part("journal/memo.txt", 2);',
        'say remove_path_part(".", 0);',
        'say remove_path_part("/", 0);',
        'say replace_path_part("journal/memo.txt", 2, "list.txt");',
        'say replace_path_part("journal/memo.txt", 1, " list.txt");',
        'say count_hidden_entries("no_such_folder_xyz");',
        "say count_symlinks(1);",
        'say total_file_size("no_such_folder_xyz");',
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_comparison_and_listing_of_wrong_kind_are_errors(tmp_path):
    target = tmp_path / "memo.txt"
    target.write_text("memo", encoding="utf-8")
    folder = tmp_path / "sub"
    folder.mkdir()

    for source in (
        f'say is_newer_file("{folder}", "{target}");',
        f'say is_larger_file("{target}", "{folder}");',
        f'say count_hidden_entries("{target}");',
        f'say count_symlinks("{target}");',
        f'say total_file_size("{target}");',
    ):
        with pytest.raises(AslRuntimeError, match="line 1:"):
            Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say remove_path_part("memo.txt", 1);'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe parent_path(path) { serve "自前"; }'
        'say parent_path("journal/memo.txt");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_compartments_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "compartments.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: フォルダがありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion8(capsys):
    out = _run_repl(
        ':help\nsay parent_path("journal/memo.txt");\n:quit\n',
        capsys,
    )

    assert "parent_path" in out
    assert "AURORA: journal\n" in out
