"""Phase 84 ファイルとパスの拡充 6 のテスト（#84）。

is_executable_path / is_broken_symlink / is_same_entry /
sanitize_file_name / contract_home_path /
lower_path_extension / upper_path_extension / unique_path /
list_hidden_entries / list_symlinks / count_files /
count_folders / extension_counts を、字句解析から評価・
CLI・対話モードまで通して確認する。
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


# 📌 名前の安全化と拡張子の大小変換
def test_sanitize_and_extension_case(capsys):
    out = _run(
        'say sanitize_file_name("memo.txt");'
        'say sanitize_file_name("a/b:c?.txt");'
        'say sanitize_file_name(" memo. ");'
        'say sanitize_file_name("");'
        'say sanitize_file_name("...");'
        'say sanitize_file_name("CON.txt");'
        'say sanitize_file_name("com1");'
        'say sanitize_file_name(".hidden");'
        'say lower_path_extension("journal/Memo.TXT");'
        'say lower_path_extension("archive.TAR.GZ");'
        'say lower_path_extension(".hidden");'
        'say upper_path_extension("journal/memo.txt");'
        'say upper_path_extension("memo");'
        'say upper_path_extension("/memo.md");',
        capsys,
    )

    assert out == (
        "AURORA: memo.txt\n"
        "AURORA: a_b_c_.txt\n"
        "AURORA: memo\n"
        "AURORA: _\n"
        "AURORA: _\n"
        "AURORA: CON_.txt\n"
        "AURORA: com1_\n"
        "AURORA: .hidden\n"
        "AURORA: journal/Memo.txt\n"
        "AURORA: archive.TAR.gz\n"
        "AURORA: .hidden\n"
        "AURORA: journal/memo.TXT\n"
        "AURORA: memo\n"
        "AURORA: /memo.MD\n"
    )


# 📌 ホームの短縮
def test_contract_home_path(capsys):
    home = Path.home()

    out = _run(
        f'say contract_home_path("{home}");'
        f'say contract_home_path("{home}/journal/memo.txt");'
        'say contract_home_path("journal/memo.txt");'
        'say contract_home_path("/journal/memo.txt");',
        capsys,
    )

    assert out == (
        "AURORA: ~\n"
        "AURORA: ~/journal/memo.txt\n"
        "AURORA: journal/memo.txt\n"
        "AURORA: /journal/memo.txt\n"
    )


# 📌 判定と重ならない名前
def test_judgement_and_unique_path(capsys, tmp_path, monkeypatch):
    # 📁 Windows は実行できる拡張子（.bat など）で判定する。
    script = tmp_path / ("run.bat" if os.name == "nt" else "run.sh")
    script.write_text("#!/bin/sh\n", encoding="utf-8")
    script.chmod(0o755)
    memo = tmp_path / "memo.txt"
    memo.write_text("memo", encoding="utf-8")
    (tmp_path / "memo-1.txt").write_text("memo", encoding="utf-8")
    link = tmp_path / "link.txt"
    link.symlink_to(memo)
    broken = tmp_path / "broken.txt"
    broken.symlink_to(tmp_path / "no_such.txt")
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say is_executable_path("{script.as_posix()}");'
        f'say is_executable_path("{memo.as_posix()}");'
        f'say is_executable_path("{tmp_path.as_posix()}/no_such");'
        f'say is_broken_symlink("{broken.as_posix()}");'
        f'say is_broken_symlink("{link.as_posix()}");'
        f'say is_broken_symlink("{memo.as_posix()}");'
        f'say is_same_entry("{memo.as_posix()}", "{link.as_posix()}");'
        f'say is_same_entry("{memo.as_posix()}", "{script.as_posix()}");'
        f'say is_same_entry("{memo.as_posix()}", "{tmp_path.as_posix()}/no_such");'
        f'say is_same_entry("{broken.as_posix()}", "{broken.as_posix()}");'
        f'say unique_path("{tmp_path.as_posix()}/note.txt");'
        f'say unique_path("{memo.as_posix()}");'
        f'say unique_path("{broken.as_posix()}");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        f"AURORA: {tmp_path.as_posix()}/note.txt\n"
        f"AURORA: {tmp_path.as_posix()}/memo-2.txt\n"
        f"AURORA: {tmp_path.as_posix()}/broken-1.txt\n"
    )


# 📌 一覧と件数
def test_listing_and_counts(capsys, tmp_path, monkeypatch):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "b.txt").write_text("b", encoding="utf-8")
    (tmp_path / "c.TXT").write_text("c", encoding="utf-8")
    (tmp_path / "note").write_text("note", encoding="utf-8")
    (tmp_path / ".hidden").write_text("hidden", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / ".config").mkdir()
    (tmp_path / "link.txt").symlink_to(tmp_path / "a.txt")
    (tmp_path / "broken").symlink_to(tmp_path / "no_such")
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say list_hidden_entries("{tmp_path}");'
        "say list_hidden_entries();"
        f'say list_symlinks("{tmp_path}");'
        f'say count_files("{tmp_path}");'
        "say count_files();"
        f'say count_folders("{tmp_path}");'
        f'say extension_counts("{tmp_path}");'
        f'say list_hidden_entries("{empty}");'
        f'say count_files("{empty}");'
        f'say extension_counts("{empty}");',
        capsys,
    )

    assert out == (
        'AURORA: [".config", ".hidden"]\n'
        'AURORA: [".config", ".hidden"]\n'
        'AURORA: ["broken", "link.txt"]\n'
        "AURORA: 5\n"
        "AURORA: 5\n"
        "AURORA: 3\n"
        'AURORA: {"": 2, "TXT": 1, "txt": 2}\n'
        "AURORA: []\n"
        "AURORA: 0\n"
        "AURORA: {}\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        "say sanitize_file_name(1);",
        "say contract_home_path(1);",
        'say lower_path_extension("/");',
        'say upper_path_extension("..");',
        'say unique_path("");',
        "say is_executable_path(1);",
        'say is_broken_symlink("");',
        'say is_same_entry("memo.txt", 1);',
        'say list_hidden_entries("no_such_folder_xyz");',
        "say list_symlinks(1);",
        'say count_files("no_such_folder_xyz");',
        'say count_folders("no_such_folder_xyz");',
        'say extension_counts("no_such_folder_xyz");',
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_listing_of_file_is_error(tmp_path):
    target = tmp_path / "memo.txt"
    target.write_text("memo", encoding="utf-8")

    for name in (
        "list_hidden_entries",
        "list_symlinks",
        "count_files",
        "count_folders",
        "extension_counts",
    ):
        with pytest.raises(
            AslRuntimeError, match="フォルダではありません"
        ):
            Evaluator().evaluate(_parse(f'say {name}("{target}");'))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say count_files("no_such_folder_xyz");'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe sanitize_file_name(name) { serve "自前"; }'
        'say sanitize_file_name("a/b");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_cataloging_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "cataloging.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: フォルダがありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion7(capsys):
    out = _run_repl(
        ':help\nsay sanitize_file_name("a/b");\n:quit\n',
        capsys,
    )

    assert "sanitize_file_name" in out
    assert "AURORA: a_b\n" in out
