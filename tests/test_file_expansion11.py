"""Phase 128 ファイルとパスの拡充 10 のテスト（#128）。

is_path_child / is_path_parent / is_same_path_depth /
first_path_part / last_path_part / center_path_parts /
duplicate_path_part / rotate_path_parts / sort_path_parts /
unique_path_parts / list_larger_files / count_larger_files /
extension_average_sizes を、字句解析から評価・CLI・対話モード
まで通して確認する。
"""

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


# 📌 直下の子・直接の親・深さの一致
def test_child_parent_and_depth(capsys):
    out = _run(
        'say is_path_child("journal/2026/memo.txt", "journal/2026");'
        'say is_path_child("journal/2026/memo.txt", "journal");'
        'say is_path_child("journal", "journal");'
        'say is_path_child("memo.txt", ".");'
        'say is_path_child(".", ".");'
        'say is_path_child("/memo.txt", "/");'
        'say is_path_child("/", "/");'
        'say is_path_child("journal/memo.txt", "/journal");'
        'say is_path_child("/journal/memo.txt", "journal");'
        'say is_path_child("../memo.txt", "..");'
        'say is_path_parent("journal/2026", "journal/2026/memo.txt");'
        'say is_path_parent("journal", "journal/2026/memo.txt");'
        'say is_path_parent(".", "memo.txt");'
        'say is_path_parent("/", "/memo.txt");'
        'say is_path_parent("journal", "/journal/memo.txt");'
        'say is_same_path_depth("journal/memo.txt", "notes/list.txt");'
        'say is_same_path_depth("journal/memo.txt", "memo.txt");'
        'say is_same_path_depth(".", "/");'
        'say is_same_path_depth("/journal/memo.txt", "notes/list.txt");'
        'say is_same_path_depth("journal/./memo.txt", "notes/list.txt");',
        capsys,
    )

    assert out == (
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
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
    )


# 📌 最初・最後・中央の部分と、複製・回転・並び替え・重複取り除き
def test_path_part_extraction_and_editing(capsys):
    out = _run(
        'say first_path_part("journal/2026/memo.txt");'
        'say first_path_part("/journal/memo.txt");'
        'say last_path_part("journal/2026/memo.txt");'
        'say center_path_parts("journal/2026/memo.txt");'
        'say center_path_parts("journal/2026/12/memo.txt");'
        'say center_path_parts("memo.txt");'
        'say duplicate_path_part("journal/memo.txt", 0);'
        'say duplicate_path_part("journal/memo.txt", 1);'
        'say duplicate_path_part("/memo.txt", 0);'
        'say rotate_path_parts("journal/2026/memo.txt", 1);'
        'say rotate_path_parts("journal/2026/memo.txt", -1);'
        'say rotate_path_parts("journal/2026/memo.txt", 3);'
        'say rotate_path_parts("journal/2026/memo.txt", 4);'
        'say rotate_path_parts(".", 2);'
        'say rotate_path_parts("/", -1);'
        'say sort_path_parts("notes/journal/memo.txt");'
        'say sort_path_parts("/notes/journal");'
        'say sort_path_parts(".");'
        'say unique_path_parts("journal/2026/journal/memo.txt");'
        'say unique_path_parts("/journal/journal");'
        'say unique_path_parts(".");',
        capsys,
    )

    assert out == (
        "AURORA: journal\n"
        "AURORA: journal\n"
        "AURORA: memo.txt\n"
        'AURORA: ["2026"]\n'
        'AURORA: ["2026", "12"]\n'
        'AURORA: ["memo.txt"]\n'
        "AURORA: journal/journal/memo.txt\n"
        "AURORA: journal/memo.txt/memo.txt\n"
        "AURORA: /memo.txt/memo.txt\n"
        "AURORA: 2026/memo.txt/journal\n"
        "AURORA: memo.txt/journal/2026\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: 2026/memo.txt/journal\n"
        "AURORA: .\n"
        "AURORA: /\n"
        "AURORA: journal/memo.txt/notes\n"
        "AURORA: /journal/notes\n"
        "AURORA: .\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: /journal\n"
        "AURORA: .\n"
    )


# 📌 指定より大きいファイルの一覧と件数、拡張子別の平均
def test_larger_files_and_extension_averages(
    capsys, tmp_path, monkeypatch
):
    (tmp_path / "a.txt").write_text("aaa", encoding="utf-8")
    (tmp_path / "b.txt").write_text("bbbbb", encoding="utf-8")
    (tmp_path / "c.md").write_text("cc", encoding="utf-8")
    (tmp_path / ".hidden").write_text("h", encoding="utf-8")
    (tmp_path / "notes").write_text("nnnn", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "nested.txt").write_text("nested!", encoding="utf-8")
    (tmp_path / "link.txt").symlink_to(tmp_path / "b.txt")
    empty = tmp_path / "empty"
    empty.mkdir()
    monkeypatch.chdir(tmp_path)

    out = _run(
        f'say list_larger_files("{tmp_path}", 3);'
        f'say list_larger_files("{tmp_path}", 0);'
        f'say count_larger_files("{tmp_path}", 3);'
        f'say count_larger_files("{tmp_path}", 5);'
        f'say list_larger_files("{empty}", 0);'
        f'say count_larger_files("{empty}", 0);'
        f'say extension_average_sizes("{tmp_path}");'
        "say extension_average_sizes();"
        f'say extension_average_sizes("{empty}");',
        capsys,
    )

    # 📌 直下の大きさは a.txt 3・b.txt 5・c.md 2・.hidden 1・
    # notes 4。拡張子別平均は txt (3+5)/2=4、md 2、
    # 拡張子なし (.hidden と notes) (1+4)/2=2.5。
    assert out == (
        'AURORA: ["b.txt", "notes"]\n'
        'AURORA: [".hidden", "a.txt", "b.txt", "c.md", "notes"]\n'
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: []\n"
        "AURORA: 0\n"
        'AURORA: {"": 2.5, "md": 2.0, "txt": 4.0}\n'
        'AURORA: {"": 2.5, "md": 2.0, "txt": 4.0}\n'
        "AURORA: {}\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_path_child("journal/memo.txt", 1);',
        'say is_path_parent(1, "journal/memo.txt");',
        'say is_same_path_depth("memo.txt", true);',
        'say first_path_part(".");',
        'say last_path_part("/");',
        'say center_path_parts(".");',
        "say first_path_part(1);",
        'say duplicate_path_part("journal/memo.txt", 2);',
        'say duplicate_path_part("journal/memo.txt", -1);',
        'say duplicate_path_part(".", 0);',
        'say duplicate_path_part("journal/memo.txt", 1.5);',
        'say rotate_path_parts("journal/memo.txt", true);',
        'say sort_path_parts(1);',
        'say unique_path_parts("");',
        'say list_larger_files("no_such_folder_xyz", 0);',
        'say list_larger_files(".", -1);',
        'say count_larger_files(".", 1.5);',
        'say extension_average_sizes("no_such_folder_xyz");',
        "say extension_average_sizes(1);",
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_listing_of_wrong_kind_are_errors(tmp_path):
    target = tmp_path / "memo.txt"
    target.write_text("memo", encoding="utf-8")

    for source in (
        f'say list_larger_files("{target}", 0);',
        f'say count_larger_files("{target}", 0);',
        f'say extension_average_sizes("{target}");',
    ):
        with pytest.raises(AslRuntimeError, match="line 1:"):
            Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say first_path_part(".");'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe first_path_part(path) { serve "自前"; }'
        'say first_path_part("journal/memo.txt");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_pathway_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "pathway.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 取り出せる部分がありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion11(capsys):
    out = _run_repl(
        ':help\nsay first_path_part("journal/memo.txt");\n:quit\n',
        capsys,
    )

    assert "first_path_part" in out
    assert "AURORA: journal\n" in out
