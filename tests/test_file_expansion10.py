"""Phase 117 ファイルとパスの拡充 9 のテスト（#117）。

has_same_stem / is_path_descendant / is_same_size_file /
is_same_age_file / take_last_path_parts / drop_path_parts /
drop_last_path_parts / slice_path_parts / move_path_part /
swap_path_parts / list_nonempty_files / count_nonempty_files /
median_file_size を、字句解析から評価・CLI・対話モードまで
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


# 📌 名前の芯の一致と子孫関係
def test_same_stem_and_descendant(capsys):
    out = _run(
        'say has_same_stem("journal/memo.txt", "notes/memo.md");'
        'say has_same_stem("journal/memo.txt", "notes/MEMO.md");'
        'say has_same_stem("journal/memo.", "memo");'
        'say has_same_stem("journal/.hidden", "notes/.hidden.txt");'
        'say has_same_stem(".", "/");'
        'say is_path_descendant("journal/2026/memo.txt", "journal");'
        'say is_path_descendant("journal", "journal");'
        'say is_path_descendant("journal", "journal/2026");'
        'say is_path_descendant("memo.txt", ".");'
        'say is_path_descendant(".", ".");'
        'say is_path_descendant("/journal/memo.txt", "/");'
        'say is_path_descendant("/", "/");'
        'say is_path_descendant("journal/memo.txt", "/journal");'
        'say is_path_descendant("/journal/memo.txt", "journal");'
        'say is_path_descendant("../journal/memo.txt", "../journal");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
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


# 📌 部分の抽出・取り除き・移動・入れ替え
def test_path_part_editing(capsys):
    out = _run(
        'say take_last_path_parts("journal/2026/memo.txt", 2);'
        'say take_last_path_parts("journal/2026/memo.txt", 3);'
        'say take_last_path_parts("journal/2026/memo.txt", 0);'
        'say take_last_path_parts("/journal/memo.txt", 1);'
        'say take_last_path_parts("/journal/memo.txt", 0);'
        'say take_last_path_parts(".", 0);'
        'say drop_path_parts("journal/2026/memo.txt", 1);'
        'say drop_path_parts("journal/2026/memo.txt", 3);'
        'say drop_path_parts("journal/2026/memo.txt", 0);'
        'say drop_last_path_parts("journal/2026/memo.txt", 1);'
        'say drop_last_path_parts("journal/2026/memo.txt", 3);'
        'say drop_last_path_parts("/memo.txt", 1);'
        'say slice_path_parts("journal/2026/memo.txt", 1, 3);'
        'say slice_path_parts("journal/2026/memo.txt", 0, 3);'
        'say slice_path_parts("journal/2026/memo.txt", 1, 1);'
        'say slice_path_parts("/journal/memo.txt", 1, 2);'
        'say move_path_part("journal/2026/memo.txt", 0, 2);'
        'say move_path_part("journal/2026/memo.txt", 2, 0);'
        'say move_path_part("journal/2026/memo.txt", 1, 1);'
        'say swap_path_parts("journal/2026/memo.txt", 0, 2);'
        'say swap_path_parts("/journal/memo.txt", 0, 1);',
        capsys,
    )

    assert out == (
        "AURORA: 2026/memo.txt\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: .\n"
        "AURORA: /memo.txt\n"
        "AURORA: /\n"
        "AURORA: .\n"
        "AURORA: 2026/memo.txt\n"
        "AURORA: .\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: journal/2026\n"
        "AURORA: .\n"
        "AURORA: /\n"
        "AURORA: 2026/memo.txt\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: .\n"
        "AURORA: /memo.txt\n"
        "AURORA: 2026/memo.txt/journal\n"
        "AURORA: memo.txt/journal/2026\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: memo.txt/2026/journal\n"
        "AURORA: /memo.txt/journal\n"
    )


# 📌 大きさと更新日時の一致の比較
def test_same_size_and_age_file(capsys, tmp_path, monkeypatch):
    first = tmp_path / "first.txt"
    first.write_text("abc", encoding="utf-8")
    second = tmp_path / "second.txt"
    second.write_text("xyz", encoding="utf-8")
    larger = tmp_path / "larger.txt"
    larger.write_text("larger", encoding="utf-8")
    os.utime(first, (1_700_000_000, 1_700_000_000))
    os.utime(second, (1_700_000_000, 1_700_000_000))
    os.utime(larger, (1_700_000_100, 1_700_000_100))
    file_link = tmp_path / "file_link.txt"
    file_link.symlink_to(first)
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say is_same_size_file("{first}", "{second}");'
        f'say is_same_size_file("{first}", "{larger}");'
        f'say is_same_size_file("{file_link}", "{second}");'
        f'say is_same_age_file("{first}", "{second}");'
        f'say is_same_age_file("{first}", "{larger}");'
        f'say is_same_age_file("{file_link}", "{second}");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


# 📌 空でないファイルの一覧と件数、大きさの中央値
def test_nonempty_files_and_median(capsys, tmp_path, monkeypatch):
    (tmp_path / "a.txt").write_text("aaa", encoding="utf-8")
    (tmp_path / "b.txt").write_text("bbbbb", encoding="utf-8")
    (tmp_path / "c.md").write_text("", encoding="utf-8")
    (tmp_path / ".hidden").write_text("h", encoding="utf-8")
    (tmp_path / "notes").write_text("nnnn", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "nested.txt").write_text("nested", encoding="utf-8")
    (tmp_path / "link.txt").symlink_to(tmp_path / "a.txt")
    empty = tmp_path / "empty"
    empty.mkdir()
    odd = tmp_path / "odd"
    odd.mkdir()
    (odd / "one.txt").write_text("1", encoding="utf-8")
    (odd / "two.txt").write_text("22", encoding="utf-8")
    (odd / "three.txt").write_text("333333333", encoding="utf-8")
    even = tmp_path / "even"
    even.mkdir()
    (even / "one.txt").write_text("11", encoding="utf-8")
    (even / "two.txt").write_text("22222", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say list_nonempty_files("{tmp_path}");'
        "say list_nonempty_files();"
        f'say count_nonempty_files("{tmp_path}");'
        "say count_nonempty_files();"
        f'say median_file_size("{tmp_path}");'
        "say median_file_size();"
        f'say median_file_size("{odd}");'
        f'say median_file_size("{even}");'
        f'say list_nonempty_files("{empty}");'
        f'say count_nonempty_files("{empty}");'
        f'say median_file_size("{empty}");',
        capsys,
    )

    # 📌 直下の大きさは 3・5・0・1・4 で中央値は 3、
    # odd は 1・2・9 で中央値は 2。
    assert out == (
        'AURORA: [".hidden", "a.txt", "b.txt", "notes"]\n'
        'AURORA: [".hidden", "a.txt", "b.txt", "notes"]\n'
        "AURORA: 4\n"
        "AURORA: 4\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 2\n"
        "AURORA: 3.5\n"
        "AURORA: []\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say has_same_stem("memo.txt", 1);',
        'say is_path_descendant(1, "memo.txt");',
        'say is_same_size_file("no_such_a.txt", "no_such_b.txt");',
        'say is_same_age_file("memo.txt", 1);',
        'say take_last_path_parts("journal/memo.txt", 3);',
        'say take_last_path_parts("journal/memo.txt", -1);',
        'say take_last_path_parts("journal/memo.txt", 1.5);',
        'say drop_path_parts("journal/memo.txt", 3);',
        'say drop_last_path_parts("journal/memo.txt", true);',
        'say slice_path_parts("journal/memo.txt", 2, 1);',
        'say slice_path_parts("journal/memo.txt", -1, 1);',
        'say slice_path_parts("journal/memo.txt", 0, 3);',
        'say move_path_part("journal/memo.txt", 0, 2);',
        'say move_path_part(".", 0, 0);',
        'say swap_path_parts("journal/memo.txt", 0, -1);',
        'say swap_path_parts("/", 0, 0);',
        'say list_nonempty_files("no_such_folder_xyz");',
        "say count_nonempty_files(1);",
        'say median_file_size("no_such_folder_xyz");',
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
        f'say is_same_size_file("{folder}", "{target}");',
        f'say is_same_age_file("{target}", "{folder}");',
        f'say list_nonempty_files("{target}");',
        f'say count_nonempty_files("{target}");',
        f'say median_file_size("{target}");',
    ):
        with pytest.raises(AslRuntimeError, match="line 1:"):
            Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say take_last_path_parts("memo.txt", 2);'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe take_last_path_parts(path, count) { serve "自前"; }'
        'say take_last_path_parts("journal/memo.txt", 1);',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_drawer_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "drawer.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 位置が範囲外です\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion10(capsys):
    out = _run_repl(
        ':help\nsay take_last_path_parts("journal/memo.txt", 1);\n:quit\n',
        capsys,
    )

    assert "take_last_path_parts" in out
    assert "AURORA: memo.txt\n" in out
