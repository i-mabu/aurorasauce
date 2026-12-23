"""Phase 40 ファイルとパスの拡充 2 のテスト（#40）。

path_exists / path_kind / touch_file / ensure_folder /
delete_folder / list_files_recursive / folder_size /
file_modified / replace_extension / path_parts /
normalize_path / relative_path を、字句解析から評価・CLI・
対話モードまで通して確認する。相対パスは作業フォルダ基準
なので、テストでは一時フォルダへ移動して実ファイルで検証する。
"""

import datetime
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


# 📌 存在と種類
def test_path_exists_and_kind(capsys, tmp_path):
    (tmp_path / "box").mkdir()
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    out = _run(
        'say path_exists("memo.txt");'
        ' say path_exists("box");'
        ' say path_exists("nai.txt");'
        ' say path_kind("memo.txt");'
        ' say path_kind("box");'
        ' say path_kind("nai.txt");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: ファイル\nAURORA: フォルダ\nAURORA: なし\n"
    )


def test_path_kind_link_and_broken_link(capsys, tmp_path):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")
    (tmp_path / "link.txt").symlink_to(tmp_path / "memo.txt")
    (tmp_path / "broken.txt").symlink_to(tmp_path / "nai.txt")

    out = _run(
        'say path_kind("link.txt"); say path_exists("broken.txt");'
        ' say path_kind("broken.txt"); say file_exists("broken.txt");',
        capsys,
    )

    assert out == (
        "AURORA: リンク\nAURORA: true\n"
        "AURORA: リンク\nAURORA: false\n"
    )


# 📌 空ファイルとフォルダの用意・削除
def test_touch_file_creates_and_keeps_content(capsys, tmp_path):
    out = _run(
        'say touch_file("memo.txt"); say read_file("memo.txt");'
        ' write_file("memo.txt", "卵");'
        ' say touch_file("memo.txt"); say read_file("memo.txt");',
        capsys,
    )

    assert out == (
        "AURORA: memo.txt\nAURORA: \n"
        "AURORA: memo.txt\nAURORA: 卵\n"
    )
    assert (tmp_path / "memo.txt").read_text(encoding="utf-8") == "卵"


def test_touch_file_errors(capsys, tmp_path):
    (tmp_path / "box").mkdir()
    (tmp_path / "broken.txt").symlink_to(tmp_path / "nai.txt")

    with pytest.raises(RuntimeError, match="フォルダです"):
        _run('touch_file("box");', capsys)
    with pytest.raises(RuntimeError, match="リンク先がありません"):
        _run('touch_file("broken.txt");', capsys)
    with pytest.raises(RuntimeError, match="ファイルが見つかりません"):
        _run('touch_file("nai/memo.txt");', capsys)


def test_ensure_folder_makes_parents_and_is_idempotent(
    capsys, tmp_path
):
    out = _run(
        'say ensure_folder("a/b/c"); say ensure_folder("a/b/c");'
        ' say folder_exists("a/b/c");',
        capsys,
    )

    assert out == "AURORA: a/b/c\nAURORA: a/b/c\nAURORA: true\n"
    assert (tmp_path / "a" / "b" / "c").is_dir()


def test_ensure_folder_blocked_by_file(capsys, tmp_path):
    (tmp_path / "a").write_text("卵", encoding="utf-8")

    with pytest.raises(RuntimeError, match="同じ名前のファイル"):
        _run('ensure_folder("a");', capsys)
    with pytest.raises(RuntimeError, match="フォルダを作れません"):
        _run('ensure_folder("a/b");', capsys)


def test_delete_folder_empty_only(capsys, tmp_path):
    (tmp_path / "empty").mkdir()
    (tmp_path / "full").mkdir()
    (tmp_path / "full" / "memo.txt").write_text("卵", encoding="utf-8")
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    out = _run('say delete_folder("empty");', capsys)

    assert out == "AURORA: empty\n"
    assert not (tmp_path / "empty").exists()
    with pytest.raises(RuntimeError, match="中身があります"):
        _run('delete_folder("full");', capsys)
    with pytest.raises(RuntimeError, match="フォルダではありません"):
        _run('delete_folder("memo.txt");', capsys)
    with pytest.raises(RuntimeError, match="フォルダが見つかりません"):
        _run('delete_folder("nai");', capsys)
    assert (tmp_path / "full" / "memo.txt").exists()


def test_delete_folder_link_is_error(capsys, tmp_path):
    (tmp_path / "box").mkdir()
    (tmp_path / "link").symlink_to(
        tmp_path / "box", target_is_directory=True
    )

    with pytest.raises(RuntimeError, match="リンクです"):
        _run('delete_folder("link");', capsys)

    assert (tmp_path / "box").is_dir()


# 📌 入れ子の一覧と大きさ
def test_list_files_recursive(capsys, tmp_path):
    (tmp_path / "box" / "inner").mkdir(parents=True)
    (tmp_path / "box" / "b.txt").write_text("b", encoding="utf-8")
    (tmp_path / "box" / "inner" / "a.txt").write_text(
        "a", encoding="utf-8"
    )
    (tmp_path / "box" / ".hidden").write_text("h", encoding="utf-8")
    (tmp_path / "box" / "empty").mkdir()

    out = _run('say list_files_recursive("box");', capsys)

    assert out == (
        'AURORA: [".hidden", "b.txt", "inner/a.txt"]\n'
    )


def test_list_files_recursive_no_argument_and_errors(
    capsys, tmp_path
):
    (tmp_path / "memo.txt").write_text("卵", encoding="utf-8")

    out = _run("say list_files_recursive();", capsys)

    assert out == 'AURORA: ["memo.txt"]\n'
    with pytest.raises(RuntimeError, match="フォルダではありません"):
        _run('say list_files_recursive("memo.txt");', capsys)
    with pytest.raises(RuntimeError, match="フォルダが見つかりません"):
        _run('say list_files_recursive("nai");', capsys)


def test_folder_size(capsys, tmp_path):
    (tmp_path / "box" / "inner").mkdir(parents=True)
    (tmp_path / "box" / "a.txt").write_bytes(b"12345")
    (tmp_path / "box" / "inner" / "b.txt").write_bytes(b"123")
    (tmp_path / "box" / ".hidden").write_bytes(b"12")
    (tmp_path / "empty").mkdir()

    out = _run(
        'say folder_size("box"); say folder_size("empty");', capsys
    )

    assert out == "AURORA: 10\nAURORA: 0\n"
    with pytest.raises(RuntimeError, match="フォルダではありません"):
        _run('say folder_size("box/a.txt");', capsys)
    with pytest.raises(RuntimeError, match="フォルダが見つかりません"):
        _run('say folder_size("nai");', capsys)


def test_recursive_does_not_follow_folder_link(capsys, tmp_path):
    (tmp_path / "real").mkdir()
    (tmp_path / "real" / "memo.txt").write_bytes(b"1234")
    (tmp_path / "box").mkdir()
    (tmp_path / "box" / "link").symlink_to(
        tmp_path / "real", target_is_directory=True
    )

    out = _run(
        'say list_files_recursive("box"); say folder_size("box");',
        capsys,
    )

    assert out == "AURORA: []\nAURORA: 0\n"


# 📌 更新日時
def test_file_modified(capsys, tmp_path):
    target = tmp_path / "memo.txt"
    target.write_text("卵", encoding="utf-8")
    moment = datetime.datetime(2026, 12, 23, 13, 5, 9)
    stamp = moment.timestamp()
    os.utime(target, (stamp, stamp))

    out = _run('say file_modified("memo.txt");', capsys)

    assert out == "AURORA: 2026-12-23 13:05:09\n"


def test_file_modified_errors(capsys, tmp_path):
    (tmp_path / "box").mkdir()

    with pytest.raises(RuntimeError, match="フォルダです"):
        _run('say file_modified("box");', capsys)
    with pytest.raises(RuntimeError, match="ファイルが見つかりません"):
        _run('say file_modified("nai.txt");', capsys)


# 📌 パスの形だけを扱う操作
def test_replace_extension(capsys):
    out = _run(
        'say replace_extension("journal/memo.txt", "md");'
        ' say replace_extension("journal/memo.txt", ".md");'
        ' say replace_extension("journal/memo.txt", "");'
        ' say replace_extension("memo", "txt");'
        ' say replace_extension("archive.tar.gz", "zip");'
        ' say replace_extension(".hidden", "txt");'
        ' say replace_extension("memo.", "txt");'
        ' say replace_extension("/memo.txt", "md");',
        capsys,
    )

    assert out == (
        "AURORA: journal/memo.md\n"
        "AURORA: journal/memo.md\n"
        "AURORA: journal/memo\n"
        "AURORA: memo.txt\n"
        "AURORA: archive.tar.zip\n"
        "AURORA: .hidden.txt\n"
        "AURORA: memo.txt\n"
        "AURORA: /memo.md\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say replace_extension("memo.txt", 1);',
        'say replace_extension("memo.txt", "tar.gz");',
        'say replace_extension("memo.txt", "a/b");',
        'say replace_extension("memo.txt", " txt");',
        'say replace_extension("/", "txt");',
        'say replace_extension("..", "txt");',
    ],
)
def test_replace_extension_bad_shape(source, capsys):
    with pytest.raises(RuntimeError, match="replace_extension"):
        _run(source, capsys)


def test_path_parts_and_normalize(capsys):
    out = _run(
        'say path_parts("journal/2026/memo.txt");'
        ' say path_parts("/journal/memo.txt");'
        ' say path_parts("memo.txt");'
        ' say path_parts("../memo.txt");'
        ' say normalize_path("journal/./2026/../memo.txt");'
        ' say normalize_path("/../memo.txt");'
        ' say normalize_path("../memo.txt");'
        ' say normalize_path("journal/");',
        capsys,
    )

    assert out == (
        'AURORA: ["journal", "2026", "memo.txt"]\n'
        'AURORA: ["/", "journal", "memo.txt"]\n'
        'AURORA: ["memo.txt"]\n'
        'AURORA: ["..", "memo.txt"]\n'
        "AURORA: journal/memo.txt\n"
        "AURORA: /memo.txt\n"
        "AURORA: ../memo.txt\n"
        "AURORA: journal\n"
    )


def test_relative_path(capsys):
    out = _run(
        'say relative_path("journal/2026/memo.txt", "journal");'
        ' say relative_path("journal", "journal/2026");'
        ' say relative_path("journal", "journal");'
        ' say relative_path("/a/b/memo.txt", "/a/c");'
        ' say relative_path("../memo.txt", "../journal");',
        capsys,
    )

    assert out == (
        "AURORA: 2026/memo.txt\n"
        "AURORA: ..\n"
        "AURORA: .\n"
        "AURORA: ../b/memo.txt\n"
        "AURORA: ../memo.txt\n"
    )


def test_relative_path_mixed_absolute_is_error(capsys):
    with pytest.raises(RuntimeError, match="絶対パス同士か相対パス同士"):
        _run('say relative_path("/memo.txt", "journal");', capsys)
    with pytest.raises(RuntimeError, match="絶対パス同士か相対パス同士"):
        _run('say relative_path("memo.txt", "/journal");', capsys)


def test_lexical_ops_do_not_require_existence(capsys):
    out = _run(
        'say replace_extension("nai/memo.txt", "md");'
        ' say normalize_path("nai/../memo.txt");'
        ' say path_exists("nai/memo.txt");',
        capsys,
    )

    assert out == (
        "AURORA: nai/memo.md\nAURORA: memo.txt\nAURORA: false\n"
    )


# 📌 引数の誤り・同名レシピ優先
@pytest.mark.parametrize(
    "source",
    [
        'say path_exists("");',
        "say path_kind(1);",
        'touch_file("   ");',
        "ensure_folder(true);",
        'delete_folder("");',
        "say list_files_recursive(1);",
        'say folder_size("");',
        "say file_modified(1);",
        'say replace_extension("", "txt");',
        "say path_parts(1);",
        'say normalize_path("");',
        'say relative_path("memo.txt", "");',
    ],
)
def test_bad_path_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="パスは"):
        _run(source, capsys)


def test_arity_is_checked(capsys):
    with pytest.raises(RuntimeError, match="path_exists の引数は 1 個"):
        _run("path_exists();", capsys)
    with pytest.raises(
        RuntimeError, match="replace_extension の引数は 2 個"
    ):
        _run('say replace_extension("memo.txt");', capsys)
    with pytest.raises(
        RuntimeError, match="relative_path の引数は 2 個"
    ):
        _run('say relative_path("memo.txt");', capsys)
    with pytest.raises(
        RuntimeError, match="list_files_recursive の引数は 0 個か 1 個"
    ):
        _run('say list_files_recursive("a", "b");', capsys)


def test_same_name_recipe_takes_precedence(capsys, tmp_path):
    out = _run(
        'recipe touch_file(path) { serve "作りません"; }'
        ' say touch_file("memo.txt");'
        ' recipe normalize_path(path) { serve "整えません"; }'
        ' say normalize_path("a/../memo.txt");',
        capsys,
    )

    assert out == "AURORA: 作りません\nAURORA: 整えません\n"
    assert not (tmp_path / "memo.txt").exists()


def test_names_are_not_reserved(capsys):
    out = _run("add path_kind = 3; say path_kind;", capsys)

    assert out == "AURORA: 3\n"


def test_errors_are_rescuable(capsys):
    out = _run(
        'try { delete_folder("nai"); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert "フォルダが見つかりません" in out


# 📌 対話モードと CLI
def test_repl_can_touch_and_check(capsys, tmp_path):
    lines = iter(
        [
            'ensure_folder("box/inner")',
            'touch_file("box/inner/memo.txt")',
            'list_files_recursive("box")',
            'replace_extension("box/inner/memo.txt", "md")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "inner/memo.txt" in out
    assert "box/inner/memo.md" in out
    assert (tmp_path / "box" / "inner" / "memo.txt").exists()


def test_cli_e2e_storage(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'ensure_folder("storage/dry");\n'
        'write_file("storage/dry/rice.txt", "rice");\n'
        'say list_files_recursive("storage");\n'
        'say folder_size("storage");\n'
        'say replace_extension("storage/dry/rice.txt", "md");\n',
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
        'AURORA: ["dry/rice.txt"]\n'
        "AURORA: 4\n"
        "AURORA: storage/dry/rice.md\n"
    )
    assert result.stderr == ""
