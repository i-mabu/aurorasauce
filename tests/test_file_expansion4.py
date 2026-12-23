"""Phase 51 ファイルとパスの拡充 3 のテスト（#51）。

path_ancestors / path_depth / path_extensions /
strip_extensions / is_relative_path / is_hidden_path /
has_extension / is_same_path / is_path_inside / common_path /
with_path_name / add_path_suffix を、字句解析から評価・CLI・
対話モードまで通して確認する。実在は確かめない。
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


# 📌 パスの分解
def test_path_ancestors_and_depth(capsys):
    out = _run(
        'say path_ancestors("journal/2026/memo.txt");'
        'say path_ancestors("memo.txt");'
        'say path_ancestors("/journal/memo.txt");'
        'say path_ancestors(".");'
        'say path_ancestors("journal/./2026/../memo.txt");'
        'say path_depth("journal/2026/memo.txt");'
        'say path_depth("/memo.txt");'
        'say path_depth(".");'
        'say path_depth("../memo.txt");',
        capsys,
    )

    assert out == (
        'AURORA: ["journal/2026", "journal", "."]\n'
        'AURORA: ["."]\n'
        'AURORA: ["/journal", "/"]\n'
        "AURORA: []\n"
        'AURORA: ["journal", "."]\n'
        "AURORA: 3\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
    )


def test_path_extensions_and_strip_extensions(capsys):
    out = _run(
        'say path_extensions("archive.tar.gz");'
        'say path_extensions("memo.txt");'
        'say path_extensions(".hidden");'
        'say path_extensions(".tar.gz");'
        'say path_extensions("memo.");'
        'say strip_extensions("journal/archive.tar.gz");'
        'say strip_extensions("memo.txt");'
        'say strip_extensions(".hidden");'
        'say strip_extensions(".tar.gz");'
        'say strip_extensions("memo.");'
        'say strip_extensions("..");',
        capsys,
    )

    assert out == (
        'AURORA: ["tar", "gz"]\n'
        'AURORA: ["txt"]\n'
        "AURORA: []\n"
        'AURORA: ["gz"]\n'
        "AURORA: []\n"
        "AURORA: journal/archive\n"
        "AURORA: memo\n"
        "AURORA: .hidden\n"
        "AURORA: .tar\n"
        "AURORA: memo\n"
        "AURORA: ..\n"
    )


# 📌 パスの判定
def test_path_predicates(capsys):
    out = _run(
        'say is_relative_path("journal/memo.txt");'
        'say is_relative_path("/journal/memo.txt");'
        'say is_hidden_path("journal/.cache/memo.txt");'
        'say is_hidden_path(".hidden");'
        'say is_hidden_path("../memo.txt");'
        'say is_hidden_path("journal/memo.txt");'
        'say has_extension("memo.txt");'
        'say has_extension("memo");'
        'say has_extension("memo.txt", "txt");'
        'say has_extension("memo.txt", ".txt");'
        'say has_extension("memo.txt", "md");'
        'say has_extension("archive.tar.gz", "gz");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


# 📌 パスの比較
def test_path_comparison(capsys):
    out = _run(
        'say is_same_path("journal/./memo.txt", "journal/memo.txt");'
        'say is_same_path("journal/2026/../memo.txt",'
        ' "journal/memo.txt");'
        'say is_same_path("journal/memo.txt", "journal/note.txt");'
        'say is_same_path("/journal/memo.txt", "journal/memo.txt");'
        'say is_path_inside("journal/2026/memo.txt", "journal");'
        'say is_path_inside("journal", "journal");'
        'say is_path_inside("memo.txt", ".");'
        'say is_path_inside("../memo.txt", ".");'
        'say is_path_inside("/journal/memo.txt", "/");'
        'say is_path_inside("/journal/memo.txt", "journal");'
        'say common_path("journal/2026/memo.txt",'
        ' "journal/2025/note.txt");'
        'say common_path("journal/memo.txt", "pantry/rice.txt");'
        'say common_path("/journal/memo.txt", "/pantry/rice.txt");'
        'say common_path("../journal/memo.txt", "../pantry/rice.txt");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: journal\n"
        "AURORA: .\n"
        "AURORA: /\n"
        "AURORA: ..\n"
    )


def test_common_path_mixed_absolute_is_error():
    with pytest.raises(AslRuntimeError, match="絶対パス同士"):
        Evaluator().evaluate(
            _parse('say common_path("/memo.txt", "journal");')
        )


# 📌 名前の整理
def test_with_path_name_and_add_path_suffix(capsys):
    out = _run(
        'say with_path_name("journal/memo.txt", "note.md");'
        'say with_path_name("memo.txt", "note.md");'
        'say with_path_name("/memo.txt", "note.md");'
        'say add_path_suffix("journal/memo.txt", "_old");'
        'say add_path_suffix("journal/archive.tar.gz", "_old");'
        'say add_path_suffix("memo", "_old");'
        'say add_path_suffix(".hidden", "_old");'
        'say add_path_suffix("memo.", "_old");',
        capsys,
    )

    assert out == (
        "AURORA: journal/note.md\n"
        "AURORA: note.md\n"
        "AURORA: /note.md\n"
        "AURORA: journal/memo_old.txt\n"
        "AURORA: journal/archive.tar_old.gz\n"
        "AURORA: memo_old\n"
        "AURORA: .hidden_old\n"
        "AURORA: memo_old\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say path_ancestors(1);",
        'say path_depth("");',
        "say path_extensions(true);",
        'say strip_extensions(" ");',
        "say is_relative_path(1);",
        "say is_hidden_path(1);",
        'say has_extension("memo.txt", "");',
        'say has_extension("memo.txt", "tar.gz");',
        'say has_extension("memo.txt", " txt");',
        'say has_extension("memo.txt", 1);',
        'say is_same_path("memo.txt");',
        'say is_path_inside("memo.txt", "");',
        'say common_path("memo.txt", 1);',
        'say with_path_name("journal/memo.txt", "2026/note.md");',
        'say with_path_name("journal/memo.txt", "..");',
        'say with_path_name("/", "note.md");',
        'say with_path_name("memo.txt", 1);',
        'say add_path_suffix("memo.txt", "");',
        'say add_path_suffix("memo.txt", "/old");',
        'say add_path_suffix("..", "_old");',
        'say add_path_suffix("memo.txt", 1);',
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say with_path_name("journal/memo.txt", "2026/note.md");'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe path_depth(path) { serve "自前"; }'
        'say path_depth("journal/memo.txt");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_shelving_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "shelving.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 名前だけを書いてください\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_file_expansion4(capsys):
    out = _run_repl(
        ':help\nsay path_depth("journal/memo.txt");\n:quit\n',
        capsys,
    )

    assert "path_ancestors" in out
    assert "AURORA: 2\n" in out
