"""Phase 10 ファイル分割（import）のテスト（#10）。

別ファイルの取り込みを、字句解析から評価・CLI・対話モードまで
通して確認する。ファイルは一時フォルダに作り、実ファイルで検証する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.ast import ImportStatement
from asl.cli import run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser
from asl.tokens import TokenType

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _write(base: Path, name: str, source: str) -> Path:
    path = base / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")
    return path


def _run_main(base: Path, source: str, capsys) -> str:
    main = _write(base, "main.asl", source)
    Evaluator(source_path=main).evaluate(_parse(source))
    return capsys.readouterr().out


# 📌 構文
def test_import_parses_to_statement():
    assert _parse('import "book.asl";') == [
        ImportStatement("book.asl", 1)
    ]
    tokens = Lexer('import "book";').tokenize()
    assert tokens[0].type is TokenType.IMPORT


def test_import_is_reserved_word():
    with pytest.raises(SyntaxError, match="変数名が必要です"):
        _parse("add import = 1;")


@pytest.mark.parametrize(
    "source",
    [
        'if true { import "book.asl"; }',
        'repeat 1 { import "book.asl"; }',
        'try { import "book.asl"; } rescue { say 1; }',
        'recipe f() { import "book.asl"; }',
    ],
)
def test_import_inside_block_is_syntax_error(source: str):
    with pytest.raises(
        SyntaxError, match="import はプログラムの一番外側で"
    ):
        _parse(source)


@pytest.mark.parametrize(
    "source",
    ["import;", "import book;", "import 1;", 'import "book.asl"'],
)
def test_import_needs_string_path_and_semicolon(source: str):
    with pytest.raises(SyntaxError):
        _parse(source)


# 📌 取り込みの基本
def test_import_brings_recipes_and_variables(tmp_path, capsys):
    _write(
        tmp_path,
        "book.asl",
        "add sugar = 100;\n"
        "recipe double(x) { serve x * 2; }\n",
    )

    out = _run_main(
        tmp_path,
        'import "book.asl";\nsay sugar;\nsay double(sugar);\n',
        capsys,
    )

    assert out == "AURORA: 100\nAURORA: 200\n"


def test_import_extension_can_be_omitted(tmp_path, capsys):
    _write(tmp_path, "book.asl", 'say "読み込みました";\n')

    out = _run_main(tmp_path, 'import "book";\n', capsys)

    assert out == "AURORA: 読み込みました\n"


def test_import_runs_at_written_place(tmp_path, capsys):
    _write(tmp_path, "book.asl", 'say "本";\n')

    out = _run_main(
        tmp_path,
        'say "前";\nimport "book.asl";\nsay "後";\n',
        capsys,
    )

    assert out == "AURORA: 前\nAURORA: 本\nAURORA: 後\n"


def test_import_path_is_relative_to_importing_file(
    tmp_path, capsys, monkeypatch
):
    # 📚 作業フォルダではなく、取り込むファイルの場所が基準になる。
    _write(tmp_path, "sub/book.asl", 'say "本";\n')
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)

    out = _run_main(tmp_path, 'import "sub/book.asl";\n', capsys)

    assert out == "AURORA: 本\n"


def test_nested_import_is_relative_to_its_own_file(tmp_path, capsys):
    _write(tmp_path, "sub/helper.asl", 'say "助っ人";\n')
    _write(tmp_path, "sub/book.asl", 'import "helper.asl";\n')

    out = _run_main(tmp_path, 'import "sub/book.asl";\n', capsys)

    assert out == "AURORA: 助っ人\n"


def test_import_absolute_path(tmp_path, capsys):
    book = _write(tmp_path, "book.asl", 'say "本";\n')

    out = _run_main(tmp_path, f'import "{book}";\n', capsys)

    assert out == "AURORA: 本\n"


# 📌 二重取り込みと循環
def test_same_file_is_imported_once(tmp_path, capsys):
    _write(tmp_path, "book.asl", 'say "本";\n')

    out = _run_main(
        tmp_path,
        'import "book";\nimport "book.asl";\nimport "./book.asl";\n',
        capsys,
    )

    assert out == "AURORA: 本\n"


def test_diamond_import_is_once(tmp_path, capsys):
    _write(tmp_path, "base.asl", 'say "土台";\n')
    _write(tmp_path, "left.asl", 'import "base.asl";\n')
    _write(tmp_path, "right.asl", 'import "base.asl";\n')

    out = _run_main(
        tmp_path,
        'import "left.asl";\nimport "right.asl";\n',
        capsys,
    )

    assert out == "AURORA: 土台\n"


def test_self_import_is_cycle(tmp_path, capsys):
    with pytest.raises(RuntimeError, match="循環しています"):
        _run_main(tmp_path, 'import "main.asl";\n', capsys)


def test_mutual_import_is_cycle_with_chain(tmp_path, capsys):
    _write(tmp_path, "a.asl", 'import "b.asl";\n')
    _write(tmp_path, "b.asl", 'import "a.asl";\n')

    with pytest.raises(
        RuntimeError, match=r"循環しています（main\.asl → a\.asl"
    ):
        _run_main(tmp_path, 'import "a.asl";\n', capsys)


def test_failed_import_can_be_retried(tmp_path, capsys):
    main = _write(tmp_path, "main.asl", 'import "book.asl";\n')
    evaluator = Evaluator(source_path=main)
    with pytest.raises(RuntimeError, match="見つかりません"):
        evaluator.evaluate(_parse('import "book.asl";\n'))

    # 📚 直してからもう一度取り込める（取り込み済みにしない）。
    _write(tmp_path, "book.asl", 'say "本";\n')
    evaluator.evaluate(_parse('import "book.asl";\n'))

    assert capsys.readouterr().out == "AURORA: 本\n"


# 📌 エラーの場所表示
def test_missing_file_is_japanese_error(tmp_path, capsys):
    with pytest.raises(
        RuntimeError,
        match=r"line 1: 取り込むファイルが見つかりません: nope\.asl",
    ):
        _run_main(tmp_path, 'import "nope.asl";\n', capsys)


def test_empty_path_is_error(tmp_path, capsys):
    with pytest.raises(RuntimeError, match="ファイル名は空にできません"):
        _run_main(tmp_path, 'import "";\n', capsys)


def test_directory_is_error(tmp_path, capsys):
    (tmp_path / "book.asl").mkdir()

    with pytest.raises(RuntimeError, match="ディレクトリです"):
        _run_main(tmp_path, 'import "book.asl";\n', capsys)


def test_non_utf8_file_is_error(tmp_path, capsys):
    (tmp_path / "book.asl").write_bytes(b"\xff\xfe\x00")

    with pytest.raises(RuntimeError, match="UTF-8 ではありません"):
        _run_main(tmp_path, 'import "book.asl";\n', capsys)


def test_unreadable_file_is_error(tmp_path, capsys, monkeypatch):
    _write(tmp_path, "book.asl", 'say "本";\n')
    original = Path.read_text

    def _deny(self, *args, **kwargs):
        if self.name == "book.asl":
            raise PermissionError("denied")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", _deny)

    with pytest.raises(RuntimeError, match="開けません"):
        _run_main(tmp_path, 'import "book.asl";\n', capsys)


def test_syntax_error_shows_file_and_line(
    tmp_path, capsys, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    _write(tmp_path, "book.asl", 'say "ok";\nadd = 1;\n')

    with pytest.raises(SyntaxError, match=r"book\.asl:2:"):
        _run_main(tmp_path, 'import "book.asl";\n', capsys)


def test_runtime_error_shows_file_and_line(
    tmp_path, capsys, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    _write(tmp_path, "book.asl", 'say "ok";\nsay missing;\n')

    with pytest.raises(
        RuntimeError, match=r"book\.asl:2: 変数 'missing'"
    ):
        _run_main(tmp_path, 'import "book.asl";\n', capsys)


def test_recipe_error_shows_defining_file(
    tmp_path, capsys, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    _write(
        tmp_path,
        "book.asl",
        "recipe boom() {\n  serve 1 / 0;\n}\n",
    )

    with pytest.raises(
        RuntimeError, match=r"book\.asl:2: 0 で割ることはできません"
    ):
        _run_main(
            tmp_path, 'import "book.asl";\nsay boom();\n', capsys
        )


def test_imported_recipe_error_can_be_rescued(
    tmp_path, capsys, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    _write(tmp_path, "book.asl", "recipe boom() { serve 1 / 0; }\n")

    out = _run_main(
        tmp_path,
        'import "book.asl";\n'
        "try {\n"
        "  say boom();\n"
        "} rescue problem {\n"
        "  say problem;\n"
        "}\n",
        capsys,
    )

    assert out == "AURORA: book.asl:1: 0 で割ることはできません\n"


# 📌 対話モードと CLI
def test_repl_import_is_relative_to_cwd(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _write(
        tmp_path,
        "book.asl",
        "recipe double(x) { serve x * 2; }\n",
    )
    lines = iter(
        ['import "book";', 'import "book.asl";', "double(21)", ":quit"]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "42" in out


def test_cli_import_end_to_end(tmp_path):
    _write(
        tmp_path,
        "book.asl",
        "recipe double(x) { serve x * 2; }\n",
    )
    main = _write(
        tmp_path, "main.asl", 'import "book";\nsay double(21);\n'
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(main)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "AURORA: 42\n"
    assert result.stderr == ""


def test_cli_import_error_end_to_end(tmp_path):
    _write(tmp_path, "book.asl", "say missing;\n")
    main = _write(tmp_path, "main.asl", 'import "book.asl";\n')
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(main)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert "book.asl:1:" in result.stderr
    assert "Traceback" not in result.stderr
