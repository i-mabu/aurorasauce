"""Phase 106 ファイルとパスの拡充 8 のテスト（#106）。

is_older_file / is_smaller_file / has_same_name /
is_path_ancestor / path_part / drop_first_path_part /
drop_last_path_part / reverse_path_parts / take_path_parts /
list_empty_files / count_empty_files / average_file_size /
extension_total_sizes を、字句解析から評価・CLI・対話モード
まで通して確認する。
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


# 📌 名前の一致と祖先関係
def test_same_name_and_ancestor(capsys):
    out = _run(
        'say has_same_name("journal/memo.txt", "notes/memo.txt");'
        'say has_same_name("journal/memo.txt", "notes/MEMO.txt");'
        'say has_same_name("journal/../memo.txt", "memo.txt");'
        'say has_same_name(".", "/");'
        'say is_path_ancestor("journal", "journal/2026/memo.txt");'
        'say is_path_ancestor("journal", "journal");'
        'say is_path_ancestor("journal/2026", "journal/memo.txt");'
        'say is_path_ancestor(".", "memo.txt");'
        'say is_path_ancestor(".", ".");'
        'say is_path_ancestor("/", "/journal/memo.txt");'
        'say is_path_ancestor("/", "/");'
        'say is_path_ancestor("/journal", "journal/memo.txt");'
        'say is_path_ancestor("journal", "/journal/memo.txt");'
        'say is_path_ancestor("../journal", "../journal/memo.txt");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


# 📌 部分の取り出し・取り除き・逆順・抽出
def test_path_part_editing(capsys):
    out = _run(
        'say path_part("journal/2026/memo.txt", 0);'
        'say path_part("journal/2026/memo.txt", 2);'
        'say path_part("/journal/memo.txt", 1.0);'
        'say path_part("journal/../memo.txt", 0);'
        'say drop_first_path_part("journal/2026/memo.txt");'
        'say drop_first_path_part("memo.txt");'
        'say drop_first_path_part("/memo.txt");'
        'say drop_last_path_part("journal/2026/memo.txt");'
        'say drop_last_path_part("memo.txt");'
        'say drop_last_path_part("/memo.txt");'
        'say reverse_path_parts("journal/2026/memo.txt");'
        'say reverse_path_parts("/journal/memo.txt");'
        'say reverse_path_parts("memo.txt");'
        'say reverse_path_parts(".");'
        'say reverse_path_parts("/");'
        'say take_path_parts("journal/2026/memo.txt", 2);'
        'say take_path_parts("journal/2026/memo.txt", 3);'
        'say take_path_parts("journal/2026/memo.txt", 0);'
        'say take_path_parts("/journal/memo.txt", 1);'
        'say take_path_parts("/journal/memo.txt", 0);'
        'say take_path_parts(".", 0);',
        capsys,
    )

    assert out == (
        "AURORA: journal\n"
        "AURORA: memo.txt\n"
        "AURORA: memo.txt\n"
        "AURORA: memo.txt\n"
        "AURORA: 2026/memo.txt\n"
        "AURORA: .\n"
        "AURORA: /\n"
        "AURORA: journal/2026\n"
        "AURORA: .\n"
        "AURORA: /\n"
        "AURORA: memo.txt/2026/journal\n"
        "AURORA: /memo.txt/journal\n"
        "AURORA: memo.txt\n"
        "AURORA: .\n"
        "AURORA: /\n"
        "AURORA: journal/2026\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: .\n"
        "AURORA: /journal\n"
        "AURORA: /\n"
        "AURORA: .\n"
    )


# 📌 古い・小さいファイルかの比較
def test_older_and_smaller_file(capsys, tmp_path, monkeypatch):
    old = tmp_path / "old.txt"
    old.write_text("old", encoding="utf-8")
    new = tmp_path / "new.txt"
    new.write_text("newer and larger", encoding="utf-8")
    os.utime(old, (1_700_000_000, 1_700_000_000))
    os.utime(new, (1_700_000_100, 1_700_000_100))
    file_link = tmp_path / "file_link.txt"
    file_link.symlink_to(old)
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say is_older_file("{old}", "{new}");'
        f'say is_older_file("{new}", "{old}");'
        f'say is_older_file("{old}", "{old}");'
        f'say is_older_file("{file_link}", "{new}");'
        f'say is_smaller_file("{old}", "{new}");'
        f'say is_smaller_file("{new}", "{old}");'
        f'say is_smaller_file("{old}", "{old}");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 空ファイルの一覧と件数、平均と拡張子別の合計
def test_empty_files_and_size_aggregates(capsys, tmp_path, monkeypatch):
    (tmp_path / "a.txt").write_text("aaa", encoding="utf-8")
    (tmp_path / "b.txt").write_text("bbbbb", encoding="utf-8")
    (tmp_path / "c.md").write_text("", encoding="utf-8")
    (tmp_path / ".hidden").write_text("", encoding="utf-8")
    (tmp_path / "notes").write_text("nnnn", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "nested.txt").write_text("", encoding="utf-8")
    (tmp_path / "link.txt").symlink_to(tmp_path / "c.md")
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say list_empty_files("{tmp_path}");'
        "say list_empty_files();"
        f'say count_empty_files("{tmp_path}");'
        "say count_empty_files();"
        f'say average_file_size("{tmp_path}");'
        "say average_file_size();"
        f'say extension_total_sizes("{tmp_path}");'
        "say extension_total_sizes();"
        f'say list_empty_files("{empty}");'
        f'say count_empty_files("{empty}");'
        f'say average_file_size("{empty}");'
        f'say extension_total_sizes("{empty}");',
        capsys,
    )

    assert out == (
        'AURORA: [".hidden", "c.md"]\n'
        'AURORA: [".hidden", "c.md"]\n'
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2.4\n"
        "AURORA: 2.4\n"
        'AURORA: {"": 4, "md": 0, "txt": 8}\n'
        'AURORA: {"": 4, "md": 0, "txt": 8}\n'
        "AURORA: []\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: {}\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_older_file("memo.txt", 1);',
        'say is_smaller_file("no_such_a.txt", "no_such_b.txt");',
        'say has_same_name("memo.txt", 1);',
        'say is_path_ancestor(1, "memo.txt");',
        "say path_part(1, 0);",
        'say path_part("journal/memo.txt", 2);',
        'say path_part("journal/memo.txt", -1);',
        'say path_part("journal/memo.txt", 0.5);',
        'say path_part("journal/memo.txt", true);',
        'say path_part(".", 0);',
        'say path_part("/", 0);',
        'say drop_first_path_part(".");',
        'say drop_last_path_part("/");',
        "say reverse_path_parts(1);",
        'say take_path_parts("journal/memo.txt", 3);',
        'say take_path_parts("journal/memo.txt", -1);',
        'say take_path_parts("journal/memo.txt", 1.5);',
        'say list_empty_files("no_such_folder_xyz");',
        "say count_empty_files(1);",
        'say average_file_size("no_such_folder_xyz");',
        'say extension_total_sizes("no_such_folder_xyz");',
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
        f'say is_older_file("{folder}", "{target}");',
        f'say is_smaller_file("{target}", "{folder}");',
        f'say list_empty_files("{target}");',
        f'say count_empty_files("{target}");',
        f'say average_file_size("{target}");',
        f'say extension_total_sizes("{target}");',
    ):
        with pytest.raises(AslRuntimeError, match="line 1:"):
            Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say take_path_parts("memo.txt", 2);'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe path_part(path, position) { serve "自前"; }'
        'say path_part("journal/memo.txt", 0);',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_cubby_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "cubby.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 位置が範囲外です\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion9(capsys):
    out = _run_repl(
        ':help\nsay path_part("journal/memo.txt", 1);\n:quit\n',
        capsys,
    )

    assert "path_part" in out
    assert "AURORA: memo.txt\n" in out
