"""Phase 18 型の確認のテスト（#18）。

type_of(値) が型名を日本語の文字列で返すこと、is_number などの
判定が真偽値で返ること、数値は整数と小数を区別しない型のまま
is_integer / is_decimal で値の形だけを確かめられること、真偽値は
数値として扱われないこと、同名レシピが優先されることを確認する。
"""

import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import main, run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())
    return capsys.readouterr().out


# 📌 type_of() の基本
@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2", "数値"),
        ("2.5", "数値"),
        ("-3", "数値"),
        ('"卵"', "文字列"),
        ('""', "文字列"),
        ("true", "真偽値"),
        ("false", "真偽値"),
        ("[]", "リスト"),
        ('["卵", 2]', "リスト"),
        ("{}", "辞書"),
        ('{"卵": 2}', "辞書"),
    ],
)
def test_type_of_returns_japanese_type_name(capsys, expression, expected):
    out = _run(f"say type_of({expression});", capsys)

    assert out == f"AURORA: {expected}\n"


def test_type_of_result_can_be_compared(capsys):
    out = _run(
        'add value = [1, 2];'
        ' if type_of(value) == "リスト" { say count(value); }',
        capsys,
    )

    assert out == "AURORA: 2\n"


def test_type_of_inside_recipe(capsys):
    out = _run(
        "recipe describe(value) { serve type_of(value); }"
        ' say describe("卵"); say describe(2);',
        capsys,
    )

    assert out == "AURORA: 文字列\nAURORA: 数値\n"


# 📌 型ごとの判定
@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("is_number(2)", "true"),
        ("is_number(2.5)", "true"),
        ("is_number(true)", "false"),
        ('is_number("2")', "false"),
        ('is_text("卵")', "true"),
        ("is_text(2)", "false"),
        ("is_boolean(true)", "true"),
        ("is_boolean(false)", "true"),
        ("is_boolean(0)", "false"),
        ("is_list([])", "true"),
        ("is_list({})", "false"),
        ("is_dict({})", "true"),
        ("is_dict([])", "false"),
    ],
)
def test_type_predicates(capsys, expression, expected):
    out = _run(f"say {expression};", capsys)

    assert out == f"AURORA: {expected}\n"


def test_predicate_in_if_condition(capsys):
    # 🔍 ask の入力は文字列なので、数として使う前に確かめられる。
    out = _run(
        'add answer = "3";'
        " if is_number(answer) { say answer + 1; }"
        " else { say number(answer) + 1; }",
        capsys,
    )

    assert out == "AURORA: 4\n"


# 📌 整数と小数の区別
@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("is_integer(2)", "true"),
        ("is_integer(2.0)", "true"),
        ("is_integer(-3)", "true"),
        ("is_integer(0)", "true"),
        ("is_integer(2.5)", "false"),
        ("is_integer(true)", "false"),
        ('is_integer("2")', "false"),
        ("is_decimal(2.5)", "true"),
        ("is_decimal(-0.5)", "true"),
        ("is_decimal(2)", "false"),
        ("is_decimal(2.0)", "false"),
        ("is_decimal(false)", "false"),
        ('is_decimal("2.5")', "false"),
    ],
)
def test_integer_and_decimal(capsys, expression, expected):
    out = _run(f"say {expression};", capsys)

    assert out == f"AURORA: {expected}\n"


def test_integer_of_computed_values(capsys):
    # 🔍 割り算の結果も、値が整数なら is_integer は true。
    out = _run(
        "say is_integer(10 / 2); say is_decimal(10 / 4);"
        " say is_integer(10 / 4);",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: true\nAURORA: false\n"


# 📌 引数の個数と同名レシピ
@pytest.mark.parametrize(
    "source",
    [
        "say type_of();",
        "say type_of(1, 2);",
        "say is_number();",
        "say is_integer(1, 2);",
    ],
)
def test_wrong_argument_count_is_japanese_error(source):
    with pytest.raises(RuntimeError, match="引数は 1 個ですが"):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_user_recipe_takes_precedence(capsys):
    out = _run(
        'recipe type_of(value) { serve "材料"; } say type_of(2);',
        capsys,
    )

    assert out == "AURORA: 材料\n"


def test_type_names_are_not_reserved_words(capsys):
    out = _run("add is_number = 3; say is_number;", capsys)

    assert out == "AURORA: 3\n"


# 📌 対話モードと CLI
def test_repl_type_check_and_help(capsys):
    answers = iter([":help", "type_of(2)", "is_list([])", ":quit"])
    result = run_repl(input_fn=lambda prompt: next(answers))

    out = capsys.readouterr().out
    assert result == 0
    assert "type_of(値) で型名" in out
    assert "数値\n" in out
    assert "true\n" in out


def test_cli_run_type_check(tmp_path, capsys):
    program = tmp_path / "types.asl"
    program.write_text(
        'say type_of({"卵": 2}); say is_decimal(2.5);\n',
        encoding="utf-8",
    )

    assert main(["run", str(program)]) == 0
    assert capsys.readouterr().out == "AURORA: 辞書\nAURORA: true\n"


def test_cli_e2e_type_check(tmp_path):
    program = tmp_path / "types.asl"
    program.write_text("say type_of([1]);\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"},
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "AURORA: リスト\n"
