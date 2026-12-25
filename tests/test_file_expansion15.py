"""Phase 165 ファイルとパスの拡充 15 のテスト（#165）。

first_fifth_path_parts / second_fifth_path_parts /
third_fifth_path_parts / fourth_fifth_path_parts /
fifth_fifth_path_parts /
path_parts_at_least_length / path_parts_at_most_length /
path_parts_exactly_length /
count_path_parts_exactly_length /
adjacent_path_part_length_sums /
list_files_at_most_size / count_files_at_most_size /
list_files_exactly_size / count_files_exactly_size を、
字句解析から評価・CLI・対話モードまで通して確認する。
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


# 📌 5 等分した各部分
def test_fifths(capsys):
    path = '"journal/26/spring-notes/memo.txt/archive/2026/final"'
    out = _run(
        f"say first_fifth_path_parts({path});"
        f"say second_fifth_path_parts({path});"
        f"say third_fifth_path_parts({path});"
        f"say fourth_fifth_path_parts({path});"
        f"say fifth_fifth_path_parts({path});"
        'say first_fifth_path_parts("a/bb");'
        'say second_fifth_path_parts("a/bb");'
        'say third_fifth_path_parts("a/bb");'
        'say fourth_fifth_path_parts("a/bb");'
        'say fifth_fifth_path_parts("a/bb");'
        'say first_fifth_path_parts(".");'
        'say fifth_fifth_path_parts("/");'
        'say second_fifth_path_parts("/journal/2026/memo.txt");'
        'say first_fifth_path_parts("journal/./2026/../notes");',
        capsys,
    )

    assert out == (
        'AURORA: ["journal", "26"]\n'
        'AURORA: ["spring-notes", "memo.txt"]\n'
        'AURORA: ["archive"]\n'
        'AURORA: ["2026"]\n'
        'AURORA: ["final"]\n'
        'AURORA: ["a"]\n'
        'AURORA: ["bb"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["2026"]\n'
        'AURORA: ["journal"]\n'
    )


# 📌 境界以上・以下・ちょうどの長さの部分と、ちょうどの件数
def test_extraction_and_count(capsys):
    path = '"journal/26/spring-notes/memo.txt/archive/2026/final"'
    out = _run(
        f"say path_parts_at_least_length({path}, 7);"
        f"say path_parts_at_most_length({path}, 5);"
        f"say path_parts_exactly_length({path}, 7);"
        f"say count_path_parts_exactly_length({path}, 7);"
        'say path_parts_at_least_length("a/bb", 2);'
        'say path_parts_at_most_length("a/bb", 2);'
        'say path_parts_exactly_length("a/bb", 2);'
        'say count_path_parts_exactly_length("a/bb", 3);'
        'say path_parts_at_most_length(".", 0);'
        'say count_path_parts_exactly_length(".", 0);',
        capsys,
    )

    assert out == (
        'AURORA: ["journal", "spring-notes", "memo.txt", '
        '"archive"]\n'
        'AURORA: ["26", "2026", "final"]\n'
        'AURORA: ["journal", "archive"]\n'
        "AURORA: 2\n"
        'AURORA: ["bb"]\n'
        'AURORA: ["a", "bb"]\n'
        'AURORA: ["bb"]\n'
        "AURORA: 0\n"
        "AURORA: []\n"
        "AURORA: 0\n"
    )


# 📌 隣り合う部分の長さの和
def test_adjacent_sums(capsys):
    path = '"journal/26/spring-notes/memo.txt/archive/2026/final"'
    out = _run(
        f"say adjacent_path_part_length_sums({path});"
        'say adjacent_path_part_length_sums("memo.txt");'
        'say adjacent_path_part_length_sums(".");'
        'say adjacent_path_part_length_sums("a/bb");',
        capsys,
    )

    assert out == (
        "AURORA: [9, 14, 20, 15, 11, 9]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [3]\n"
    )


# 📌 指定の大きさ以下・ちょうどのファイルの一覧と件数
def test_files_at_most_and_exactly_size(tmp_path, capsys):
    (tmp_path / "small.txt").write_bytes(b"a")
    (tmp_path / "same.txt").write_bytes(b"abc")
    (tmp_path / "large.txt").write_bytes(b"abcdef")
    (tmp_path / ".hidden").write_bytes(b"ab")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "inner.txt").write_bytes(b"abc")
    try:
        (tmp_path / "link.txt").symlink_to(tmp_path / "same.txt")
    except OSError:
        pass
    folder = str(tmp_path).replace("\\", "/")
    out = _run(
        f'say list_files_at_most_size("{folder}", 3);'
        f'say count_files_at_most_size("{folder}", 3);'
        f'say list_files_exactly_size("{folder}", 3);'
        f'say count_files_exactly_size("{folder}", 3);'
        f'say list_files_at_most_size("{folder}", 0);'
        f'say count_files_exactly_size("{folder}", 7);',
        capsys,
    )

    assert out == (
        'AURORA: [".hidden", "same.txt", "small.txt"]\n'
        "AURORA: 3\n"
        'AURORA: ["same.txt"]\n'
        "AURORA: 1\n"
        "AURORA: []\n"
        "AURORA: 0\n"
    )


# 📌 範囲外や形の違う入力は行番号付き日本語エラー
def test_invalid_inputs_raise(tmp_path):
    folder = str(tmp_path).replace("\\", "/")
    sources = [
        "say first_fifth_path_parts(1);",
        'say path_parts_at_least_length("a/b", -1);',
        'say path_parts_at_most_length("a/b", 1.5);',
        'say path_parts_exactly_length("a/b", "1");',
        'say count_path_parts_exactly_length("a/b", -1);',
        "say adjacent_path_part_length_sums(1);",
        f'say list_files_at_most_size("{folder}", -1);',
        f'say count_files_at_most_size("{folder}", "1");',
        f'say list_files_exactly_size("{folder}/missing", 0);',
        f'say count_files_exactly_size("{folder}", 1.5);',
    ]
    for source in sources:
        with pytest.raises(AslRuntimeError, match="line 1:"):
            Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say path_parts_at_least_length("journal/memo.txt", -1);'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe first_fifth_path_parts(path) { serve "自前"; }'
        'say first_fifth_path_parts("journal/memo.txt");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_wandering_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "wandering.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 境界は 0 以上です\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion15(capsys):
    out = _run_repl(
        ":help\n"
        'say first_fifth_path_parts("journal/2026/memo.txt");\n'
        ":quit\n",
        capsys,
    )

    assert "first_fifth_path_parts" in out
    assert 'AURORA: ["journal"]\n' in out
