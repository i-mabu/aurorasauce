"""Phase 150 ファイルとパスの拡充 13 のテスト（#150）。

first_third_path_parts / middle_third_path_parts /
last_third_path_parts / drop_shortest_path_parts /
drop_longest_path_parts / keep_shortest_path_parts /
keep_longest_path_parts /
adjacent_path_part_length_differences /
reverse_sort_range_path_parts /
count_path_parts_longer_than /
count_path_parts_shorter_than /
list_files_between_sizes / count_files_between_sizes を、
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


# 📌 3 等分した前・真ん中・後ろの部分
def test_thirds(capsys):
    out = _run(
        'say first_third_path_parts("a/bb/ccc/dddd/eeeee/ff/g");'
        'say middle_third_path_parts("a/bb/ccc/dddd/eeeee/ff/g");'
        'say last_third_path_parts("a/bb/ccc/dddd/eeeee/ff/g");'
        'say first_third_path_parts("a/bb");'
        'say middle_third_path_parts("a/bb");'
        'say last_third_path_parts("a/bb");'
        'say first_third_path_parts(".");'
        'say last_third_path_parts("/");'
        'say first_third_path_parts("/journal/2026/memo.txt");'
        'say middle_third_path_parts("journal/./2026/../notes");',
        capsys,
    )

    assert out == (
        'AURORA: ["a", "bb", "ccc"]\n'
        'AURORA: ["dddd", "eeeee"]\n'
        'AURORA: ["ff", "g"]\n'
        'AURORA: ["a"]\n'
        'AURORA: ["bb"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["journal"]\n'
        'AURORA: ["notes"]\n'
    )


# 📌 短い・長い部分の取り除きと保持
def test_drop_and_keep(capsys):
    path = '"journal/26/spring-notes/memo.txt/archive/2026/final"'
    out = _run(
        f"say drop_shortest_path_parts({path}, 2);"
        f"say drop_longest_path_parts({path}, 2);"
        f"say keep_shortest_path_parts({path}, 3);"
        f"say keep_longest_path_parts({path}, 3);"
        f"say drop_shortest_path_parts({path}, 0);"
        f"say keep_longest_path_parts({path}, 0);"
        'say drop_longest_path_parts("/a/bb/ccc", 3);'
        'say keep_shortest_path_parts("/a/bb/ccc", 2);'
        'say drop_shortest_path_parts("aa/b/cc", 1);'
        'say keep_longest_path_parts("aa/b/cc", 2);',
        capsys,
    )

    assert out == (
        "AURORA: journal/spring-notes/memo.txt/archive/final\n"
        "AURORA: journal/26/archive/2026/final\n"
        "AURORA: 26/2026/final\n"
        "AURORA: spring-notes/memo.txt/journal\n"
        "AURORA: journal/26/spring-notes/memo.txt/archive/2026/final\n"
        "AURORA: .\n"
        "AURORA: /\n"
        "AURORA: /a/bb\n"
        "AURORA: aa/cc\n"
        "AURORA: aa/cc\n"
    )


# 📌 隣り合う長さの差・範囲の降順・境界の件数
def test_differences_reverse_sort_and_counts(capsys):
    path = '"journal/26/spring-notes/memo.txt/archive/2026/final"'
    out = _run(
        f"say adjacent_path_part_length_differences({path});"
        'say adjacent_path_part_length_differences("memo.txt");'
        'say adjacent_path_part_length_differences(".");'
        f"say reverse_sort_range_path_parts({path}, 0, 3);"
        'say reverse_sort_range_path_parts("a/c/b", 1, 1);'
        'say reverse_sort_range_path_parts("/a/c/b", 0, 3);'
        f"say count_path_parts_longer_than({path}, 6);"
        f"say count_path_parts_shorter_than({path}, 5);"
        'say count_path_parts_longer_than("a/bb", 2);'
        'say count_path_parts_shorter_than(".", 1);',
        capsys,
    )

    assert out == (
        "AURORA: [5, 10, 4, 1, 3, 1]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: spring-notes/journal/26/memo.txt/archive/2026/final\n"
        "AURORA: a/c/b\n"
        "AURORA: /c/b/a\n"
        "AURORA: 4\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
    )


# 📌 大きさの範囲内のファイルの一覧と件数
def test_files_between_sizes(tmp_path, capsys):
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
        f'say list_files_between_sizes("{folder}", 2, 3);'
        f'say count_files_between_sizes("{folder}", 2, 3);'
        f'say list_files_between_sizes("{folder}", 0, 0);'
        f'say count_files_between_sizes("{folder}", 0, 100);',
        capsys,
    )

    assert out == (
        'AURORA: [".hidden", "same.txt"]\n'
        "AURORA: 2\n"
        "AURORA: []\n"
        "AURORA: 4\n"
    )


# 📌 範囲外や形の違う入力は行番号付き日本語エラー
def test_invalid_inputs_raise(tmp_path):
    folder = str(tmp_path).replace("\\", "/")
    sources = [
        "say first_third_path_parts(1);",
        'say drop_shortest_path_parts("a/b", -1);',
        'say drop_longest_path_parts("a/b", 3);',
        'say keep_shortest_path_parts("a/b", 1.5);',
        'say keep_longest_path_parts("a/b", "1");',
        'say reverse_sort_range_path_parts("a/b", -1, 1);',
        'say reverse_sort_range_path_parts("a/b", 2, 1);',
        'say reverse_sort_range_path_parts("a/b", 0, 3);',
        'say count_path_parts_longer_than("a/b", -1);',
        'say count_path_parts_shorter_than("a/b", "1");',
        f'say list_files_between_sizes("{folder}", -1, 2);',
        f'say count_files_between_sizes("{folder}", 3, 2);',
        f'say list_files_between_sizes("{folder}/missing", 0, 1);',
        f'say count_files_between_sizes("{folder}", 0, "1");',
    ]
    for source in sources:
        with pytest.raises(AslRuntimeError, match="line 1:"):
            Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say drop_shortest_path_parts("journal/memo.txt", 99);'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe first_third_path_parts(path) { serve "自前"; }'
        'say first_third_path_parts("journal/memo.txt");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_trailblazing_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "trailblazing.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 個数が多すぎます\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion13(capsys):
    out = _run_repl(
        ":help\n"
        'say first_third_path_parts("journal/2026/memo.txt");\n'
        ":quit\n",
        capsys,
    )

    assert "first_third_path_parts" in out
    assert 'AURORA: ["journal"]\n' in out
