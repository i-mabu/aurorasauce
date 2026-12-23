"""Phase 25 ファイル操作の拡充（一覧・削除など）のテスト（#25）。

list_files / folder_exists / make_folder / delete_file /
rename_file / copy_file / file_size を、字句解析から評価・CLI・
対話モードまで通して確認する。相対パスは作業フォルダ基準なので、
テストでは一時フォルダへ移動して実ファイルで検証する。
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


# 📌 一覧とフォルダ
def test_list_files_is_sorted_and_shallow(capsys, tmp_path):
    (tmp_path / "b.txt").write_text("卵", encoding="utf-8")
    (tmp_path / "a.txt").write_text("牛乳", encoding="utf-8")
    (tmp_path / "box").mkdir()
    (tmp_path / "box" / "inner.txt").write_text("砂糖", encoding="utf-8")
    (tmp_path / ".hidden").write_text("塩", encoding="utf-8")

    out = _run('say list_files(); say list_files("box");', capsys)

    assert out == (
        'AURORA: [".hidden", "a.txt", "b.txt", "box"]\n'
        'AURORA: ["inner.txt"]\n'
    )


def test_list_empty_folder(capsys, tmp_path):
    (tmp_path / "box").mkdir()

    out = _run('say list_files("box");', capsys)

    assert out == "AURORA: []\n"


def test_folder_exists(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")
    (tmp_path / "box").mkdir()

    out = _run(
        'say folder_exists("box");'
        ' say folder_exists("memo.txt");'
        ' say folder_exists("nai");',
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\nAURORA: false\n"


def test_make_folder_and_idempotent(capsys, tmp_path):
    out = _run(
        'say make_folder("box"); say make_folder("box");'
        ' say folder_exists("box");',
        capsys,
    )

    assert out == "AURORA: box\nAURORA: box\nAURORA: true\n"
    assert (tmp_path / "box").is_dir()


def test_make_folder_over_file_is_error(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    with pytest.raises(RuntimeError, match="同じ名前のファイルがあります"):
        _run('make_folder("memo.txt");', capsys)

    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "卵"


def test_make_folder_missing_parent_is_error(capsys, tmp_path):
    with pytest.raises(RuntimeError, match="親フォルダがありません"):
        _run('make_folder("nai/box");', capsys)

    assert not (tmp_path / "nai").exists()


def test_list_missing_or_file_is_error(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    with pytest.raises(RuntimeError, match="フォルダが見つかりません: nai"):
        _run('say list_files("nai");', capsys)
    with pytest.raises(RuntimeError, match="フォルダではありません"):
        _run('say list_files("memo.txt");', capsys)


# 📌 削除・名前変更・複写・大きさ
def test_delete_file(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    out = _run('say delete_file("memo.txt");', capsys)

    assert out == "AURORA: memo.txt\n"
    assert not (tmp_path / "memo.txt").exists()


def test_delete_missing_is_error_and_rescuable(capsys):
    out = _run(
        'try { delete_file("nai.txt"); }'
        ' rescue problem { say problem; }'
        ' say "続けられます";',
        capsys,
    )

    assert out == (
        "AURORA: line 1: ファイルが見つかりません: nai.txt\n"
        "AURORA: 続けられます\n"
    )


def test_delete_folder_is_error_and_keeps_it(capsys, tmp_path):
    (tmp_path / "box").mkdir()
    (tmp_path / "box" / "memo.txt").write_text("卵", encoding="utf-8")

    with pytest.raises(RuntimeError, match="削除できません（フォルダです）"):
        _run('delete_file("box");', capsys)

    assert (tmp_path / "box" / "memo.txt").exists()


def test_rename_file(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")
    (tmp_path / "box").mkdir()

    out = _run('say rename_file("memo.txt", "box/new.txt");', capsys)

    assert out == "AURORA: box/new.txt\n"
    assert not (tmp_path / "memo.txt").exists()
    assert (tmp_path / "box" / "new.txt").read_text(
        encoding="utf-8"
    ) == "卵"


def test_rename_onto_existing_is_error_and_keeps_both(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")
    (tmp_path / "other.txt").write_text("牛乳", encoding="utf-8")

    with pytest.raises(RuntimeError, match="移動先にすでにあります"):
        _run('rename_file("memo.txt", "other.txt");', capsys)

    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "卵"
    assert (tmp_path / "other.txt").read_text(encoding="utf-8") == "牛乳"


def test_rename_missing_or_folder_is_error(capsys, tmp_path):
    (tmp_path / "box").mkdir()

    with pytest.raises(RuntimeError, match="ファイルが見つかりません"):
        _run('rename_file("nai.txt", "new.txt");', capsys)
    with pytest.raises(RuntimeError, match="フォルダです"):
        _run('rename_file("box", "new");', capsys)
    assert (tmp_path / "box").is_dir()


def test_copy_file_keeps_original_and_bytes(capsys, tmp_path):
    (tmp_path / "memo.txt").write_bytes(b"\x82\xa0")

    out = _run('say copy_file("memo.txt", "copy.txt");', capsys)

    assert out == "AURORA: copy.txt\n"
    assert (tmp_path / "memo.txt").read_bytes() == b"\x82\xa0"
    assert (tmp_path / "copy.txt").read_bytes() == b"\x82\xa0"


def test_copy_onto_existing_is_error(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")
    (tmp_path / "copy.txt").write_text("牛乳", encoding="utf-8")

    with pytest.raises(RuntimeError, match="移動先にすでにあります"):
        _run('copy_file("memo.txt", "copy.txt");', capsys)

    assert (tmp_path / "copy.txt").read_text(encoding="utf-8") == "牛乳"


def test_file_size_counts_bytes(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵 2個", encoding="utf-8")

    out = _run('say file_size("memo.txt");', capsys)

    assert out == "AURORA: 8\n"


def test_file_size_missing_or_folder_is_error(capsys, tmp_path):
    (tmp_path / "box").mkdir()

    with pytest.raises(RuntimeError, match="ファイルが見つかりません"):
        _run('say file_size("nai.txt");', capsys)
    with pytest.raises(RuntimeError, match="フォルダです"):
        _run('say file_size("box");', capsys)


def test_delete_symlink_keeps_target(capsys, tmp_path):
    target = tmp_path / "memo.txt"
    target.write_text("卵", encoding="utf-8")
    try:
        (tmp_path / "link.txt").symlink_to(target)
    except OSError:
        pytest.skip("シンボリックリンクを作れない環境")

    _run('delete_file("link.txt");', capsys)

    assert not (tmp_path / "link.txt").is_symlink()
    assert target.read_text(encoding="utf-8") == "卵"


# 📌 引数の誤り・同名レシピ優先
@pytest.mark.parametrize(
    "source",
    [
        'say list_files("");',
        "say list_files(1);",
        'say folder_exists("");',
        'make_folder("");',
        "delete_file(true);",
        'rename_file("memo.txt", "");',
        'copy_file("", "copy.txt");',
        'say file_size("   ");',
    ],
)
def test_bad_path_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="パスは"):
        _run(source, capsys)


def test_arity_is_checked(capsys):
    with pytest.raises(RuntimeError, match="delete_file の引数は 1 個"):
        _run("delete_file();", capsys)
    with pytest.raises(RuntimeError, match="rename_file の引数は 2 個"):
        _run('rename_file("memo.txt");', capsys)
    with pytest.raises(RuntimeError, match="list_files の引数は 0 個か 1 個"):
        _run('say list_files("a", "b");', capsys)


def test_same_name_recipe_takes_precedence(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    out = _run(
        'recipe delete_file(path) { serve "消しません"; }'
        ' say delete_file("memo.txt");',
        capsys,
    )

    assert out == "AURORA: 消しません\n"
    assert (tmp_path / "memo.txt").exists()


def test_names_are_not_reserved(capsys):
    out = _run("add list_files = 3; say list_files;", capsys)

    assert out == "AURORA: 3\n"


# 📌 対話モードと CLI
def test_repl_can_list_and_delete(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")
    lines = iter(["list_files()", 'delete_file("memo.txt")', ":quit"])

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert '"memo.txt"' in out
    assert not (tmp_path / "memo.txt").exists()


def test_cli_e2e_organize_shelf(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'make_folder("shelf");\n'
        'write_file("memo.txt", "卵");\n'
        'copy_file("memo.txt", "shelf/memo.txt");\n'
        'say list_files("shelf");\n'
        'delete_file("memo.txt");\n'
        'say file_exists("memo.txt");\n',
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
    assert result.stdout == 'AURORA: ["memo.txt"]\nAURORA: false\n'
    assert result.stderr == ""
    assert (tmp_path / "shelf" / "memo.txt").exists()
