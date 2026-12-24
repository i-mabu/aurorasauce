"""Phase 139 ファイルとパスの拡充 11 のテスト（#139）。

first_half_path_parts / second_half_path_parts /
even_index_path_parts / odd_index_path_parts /
remove_shortest_path_part / remove_longest_path_part /
sort_range_path_parts / rotate_range_path_parts /
path_parts_between_lengths / count_path_parts_between /
count_distinct_path_parts / list_smaller_files /
count_smaller_files を、字句解析から評価・CLI・対話モード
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


# 📌 前半・後半と偶数・奇数位置の部分
def test_halves_and_index_parts(capsys):
    out = _run(
        'say first_half_path_parts("a/bb/ccc/dddd");'
        'say second_half_path_parts("a/bb/ccc/dddd");'
        'say first_half_path_parts("a/bb/ccc");'
        'say second_half_path_parts("a/bb/ccc");'
        'say first_half_path_parts(".");'
        'say second_half_path_parts("/");'
        'say even_index_path_parts("a/b/c/d");'
        'say odd_index_path_parts("a/b/c/d");'
        'say even_index_path_parts(".");'
        'say odd_index_path_parts("memo.txt");'
        'say first_half_path_parts("/journal/2026/memo.txt");'
        'say even_index_path_parts("journal/./2026/../notes");',
        capsys,
    )

    assert out == (
        'AURORA: ["a", "bb"]\n'
        'AURORA: ["ccc", "dddd"]\n'
        'AURORA: ["a", "bb"]\n'
        'AURORA: ["ccc"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["a", "c"]\n'
        'AURORA: ["b", "d"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["journal", "2026"]\n'
        'AURORA: ["journal"]\n'
    )


# 📌 最短・最長の部分の取り除き
def test_remove_shortest_and_longest(capsys):
    out = _run(
        'say remove_shortest_path_part("journal/a/memo.txt");'
        'say remove_longest_path_part("journal/a/memo.txt");'
        'say remove_shortest_path_part("aa/b/cc");'
        'say remove_longest_path_part("aa/b/cc");'
        'say remove_shortest_path_part("memo.txt");'
        'say remove_longest_path_part("/memo.txt");',
        capsys,
    )

    assert out == (
        "AURORA: journal/memo.txt\n"
        "AURORA: journal/a\n"
        "AURORA: aa/cc\n"
        "AURORA: b/cc\n"
        "AURORA: .\n"
        "AURORA: /\n"
    )


# 📌 範囲の並び替えと回転
def test_sort_and_rotate_range(capsys):
    out = _run(
        'say sort_range_path_parts("notes/journal/memo.txt", 0, 2);'
        'say sort_range_path_parts("notes/journal/memo.txt", 1, 1);'
        'say sort_range_path_parts("/notes/journal", 0, 2);'
        'say rotate_range_path_parts("a/b/c/d", 1, 4, 1);'
        'say rotate_range_path_parts("a/b/c/d", 1, 4, -1);'
        'say rotate_range_path_parts("a/b/c/d", 1, 4, 7);'
        'say rotate_range_path_parts("a/b/c/d", 2, 2, 3);',
        capsys,
    )

    assert out == (
        "AURORA: journal/notes/memo.txt\n"
        "AURORA: notes/journal/memo.txt\n"
        "AURORA: /journal/notes\n"
        "AURORA: a/c/d/b\n"
        "AURORA: a/d/b/c\n"
        "AURORA: a/c/d/b\n"
        "AURORA: a/b/c/d\n"
    )


# 📌 長さ範囲の部分と件数、部分の種類数
def test_between_lengths_and_distinct(capsys):
    out = _run(
        'say path_parts_between_lengths("a/bb/ccc/dddd", 2, 3);'
        'say count_path_parts_between("a/bb/ccc/dddd", 2, 3);'
        'say path_parts_between_lengths("a/bb", 0, 0);'
        'say count_path_parts_between(".", 0, 9);'
        'say count_distinct_path_parts("journal/journal/memo.txt");'
        'say count_distinct_path_parts(".");'
        'say count_distinct_path_parts("/a/A/a");',
        capsys,
    )

    assert out == (
        'AURORA: ["bb", "ccc"]\n'
        "AURORA: 2\n"
        "AURORA: []\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
    )


# 📌 指定より小さいファイルの一覧と件数
def test_smaller_files(tmp_path, capsys):
    (tmp_path / "small.txt").write_bytes(b"a")
    (tmp_path / "same.txt").write_bytes(b"abc")
    (tmp_path / "large.txt").write_bytes(b"abcdef")
    (tmp_path / ".hidden").write_bytes(b"ab")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "inner.txt").write_bytes(b"a")
    try:
        (tmp_path / "link.txt").symlink_to(tmp_path / "small.txt")
    except OSError:
        pass
    folder = str(tmp_path).replace("\\", "/")
    out = _run(
        f'say list_smaller_files("{folder}", 3);'
        f'say count_smaller_files("{folder}", 3);'
        f'say list_smaller_files("{folder}", 0);'
        f'say count_smaller_files("{folder}", 7);',
        capsys,
    )

    assert out == (
        'AURORA: [".hidden", "small.txt"]\n'
        "AURORA: 2\n"
        "AURORA: []\n"
        "AURORA: 4\n"
    )


# 📌 範囲外や形の違う入力は行番号付き日本語エラー
def test_invalid_inputs_raise(tmp_path):
    folder = str(tmp_path).replace("\\", "/")
    sources = [
        'say first_half_path_parts(1);',
        'say remove_shortest_path_part(".");',
        'say remove_longest_path_part("/");',
        'say sort_range_path_parts("a/b", -1, 1);',
        'say sort_range_path_parts("a/b", 2, 1);',
        'say sort_range_path_parts("a/b", 0, 3);',
        'say rotate_range_path_parts("a/b", 0, 2, 1.5);',
        'say path_parts_between_lengths("a/b", -1, 2);',
        'say count_path_parts_between("a/b", 3, 2);',
        f'say list_smaller_files("{folder}", -1);',
        f'say count_smaller_files("{folder}/missing", 1);',
        f'say list_smaller_files("{folder}", "3");',
    ]
    for source in sources:
        with pytest.raises(AslRuntimeError, match="line 1:"):
            Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say remove_longest_path_part(".");'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe first_half_path_parts(path) { serve "自前"; }'
        'say first_half_path_parts("journal/memo.txt");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_wayfinding_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "wayfinding.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 取り除ける部分がありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion12(capsys):
    out = _run_repl(
        ':help\nsay first_half_path_parts("journal/memo.txt");\n:quit\n',
        capsys,
    )

    assert "first_half_path_parts" in out
    assert 'AURORA: ["journal"]\n' in out
