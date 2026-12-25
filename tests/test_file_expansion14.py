"""Phase 161 ファイルとパスの拡充 14 のテスト（#161）。

first_quarter_path_parts / second_quarter_path_parts /
third_quarter_path_parts / fourth_quarter_path_parts /
count_path_parts_at_least_length /
count_path_parts_at_most_length /
path_parts_longer_than / path_parts_shorter_than /
adjacent_path_part_length_maxima /
adjacent_path_part_length_minima /
adjacent_path_part_length_averages /
list_files_at_least_size / count_files_at_least_size を、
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


# 📌 4 等分した各部分
def test_quarters(capsys):
    path = '"journal/26/spring-notes/memo.txt/archive/2026/final"'
    out = _run(
        f"say first_quarter_path_parts({path});"
        f"say second_quarter_path_parts({path});"
        f"say third_quarter_path_parts({path});"
        f"say fourth_quarter_path_parts({path});"
        'say first_quarter_path_parts("a/bb");'
        'say second_quarter_path_parts("a/bb");'
        'say third_quarter_path_parts("a/bb");'
        'say fourth_quarter_path_parts("a/bb");'
        'say first_quarter_path_parts(".");'
        'say fourth_quarter_path_parts("/");'
        'say second_quarter_path_parts("/journal/2026/memo.txt");'
        'say first_quarter_path_parts("journal/./2026/../notes");',
        capsys,
    )

    assert out == (
        'AURORA: ["journal", "26"]\n'
        'AURORA: ["spring-notes", "memo.txt"]\n'
        'AURORA: ["archive", "2026"]\n'
        'AURORA: ["final"]\n'
        'AURORA: ["a"]\n'
        'AURORA: ["bb"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["2026"]\n'
        'AURORA: ["journal"]\n'
    )


# 📌 境界以上・以下の長さの件数と、境界より長い・短い部分
def test_counts_and_extraction(capsys):
    path = '"journal/26/spring-notes/memo.txt/archive/2026/final"'
    out = _run(
        f"say count_path_parts_at_least_length({path}, 7);"
        f"say count_path_parts_at_most_length({path}, 5);"
        f"say path_parts_longer_than({path}, 6);"
        f"say path_parts_shorter_than({path}, 5);"
        'say count_path_parts_at_least_length("a/bb", 2);'
        'say count_path_parts_at_most_length("a/bb", 2);'
        'say path_parts_longer_than("a/bb", 2);'
        'say path_parts_shorter_than("a/bb", 2);'
        'say count_path_parts_at_least_length(".", 0);'
        'say path_parts_shorter_than(".", 1);',
        capsys,
    )

    assert out == (
        "AURORA: 4\n"
        "AURORA: 3\n"
        'AURORA: ["journal", "spring-notes", "memo.txt", '
        '"archive"]\n'
        'AURORA: ["26", "2026"]\n'
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: []\n"
        'AURORA: ["a"]\n'
        "AURORA: 0\n"
        "AURORA: []\n"
    )


# 📌 隣り合う部分の長さの最大・最小・平均
def test_adjacent_lengths(capsys):
    path = '"journal/26/spring-notes/memo.txt/archive/2026/final"'
    out = _run(
        f"say adjacent_path_part_length_maxima({path});"
        f"say adjacent_path_part_length_minima({path});"
        f"say adjacent_path_part_length_averages({path});"
        'say adjacent_path_part_length_maxima("memo.txt");'
        'say adjacent_path_part_length_minima(".");'
        'say adjacent_path_part_length_averages("a/bb");',
        capsys,
    )

    assert out == (
        "AURORA: [7, 12, 12, 8, 7, 5]\n"
        "AURORA: [2, 2, 8, 7, 4, 4]\n"
        "AURORA: [4.5, 7.0, 10.0, 7.5, 5.5, 4.5]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [1.5]\n"
    )


# 📌 指定の大きさ以上のファイルの一覧と件数
def test_files_at_least_size(tmp_path, capsys):
    (tmp_path / "small.txt").write_bytes(b"a")
    (tmp_path / "same.txt").write_bytes(b"abc")
    (tmp_path / "large.txt").write_bytes(b"abcdef")
    (tmp_path / ".hidden").write_bytes(b"ab")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "inner.txt").write_bytes(b"abcdef")
    try:
        (tmp_path / "link.txt").symlink_to(tmp_path / "large.txt")
    except OSError:
        pass
    folder = str(tmp_path).replace("\\", "/")
    out = _run(
        f'say list_files_at_least_size("{folder}", 3);'
        f'say count_files_at_least_size("{folder}", 3);'
        f'say list_files_at_least_size("{folder}", 0);'
        f'say count_files_at_least_size("{folder}", 7);',
        capsys,
    )

    assert out == (
        'AURORA: ["large.txt", "same.txt"]\n'
        "AURORA: 2\n"
        'AURORA: [".hidden", "large.txt", "same.txt", '
        '"small.txt"]\n'
        "AURORA: 0\n"
    )


# 📌 範囲外や形の違う入力は行番号付き日本語エラー
def test_invalid_inputs_raise(tmp_path):
    folder = str(tmp_path).replace("\\", "/")
    sources = [
        "say first_quarter_path_parts(1);",
        'say count_path_parts_at_least_length("a/b", -1);',
        'say count_path_parts_at_most_length("a/b", 1.5);',
        'say path_parts_longer_than("a/b", "1");',
        'say path_parts_shorter_than("a/b", -1);',
        "say adjacent_path_part_length_maxima(1);",
        f'say list_files_at_least_size("{folder}", -1);',
        f'say count_files_at_least_size("{folder}", "1");',
        f'say list_files_at_least_size("{folder}/missing", 0);',
        f'say count_files_at_least_size("{folder}", 1.5);',
    ]
    for source in sources:
        with pytest.raises(AslRuntimeError, match="line 1:"):
            Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say count_path_parts_at_least_length("journal/memo.txt", -1);'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe first_quarter_path_parts(path) { serve "自前"; }'
        'say first_quarter_path_parts("journal/memo.txt");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_roaming_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "roaming.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 境界は 0 以上です\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion14(capsys):
    out = _run_repl(
        ":help\n"
        'say first_quarter_path_parts("journal/2026/memo.txt");\n'
        ":quit\n",
        capsys,
    )

    assert "first_quarter_path_parts" in out
    assert 'AURORA: ["journal"]\n' in out
