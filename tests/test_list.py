"""Phase 4 リストのテスト（#4）。

リテラル・添字参照・要素の書き換え・組み込みレシピ（count / push /
pop）・表示形式・結合・等値・参照の受け渡しと、学習者に向けた
日本語エラーを、字句解析から評価まで通して確認する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.ast import (
    AddStatement,
    IndexAssignStatement,
    IndexExpr,
    ListLiteral,
    NumberLiteral,
    SayStatement,
)
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser
from asl.tokens import TokenType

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


# 📌 字句解析と構文解析
def test_bracket_tokens():
    types = [token.type for token in Lexer("add xs = [1];").tokenize()]

    assert TokenType.LBRACKET in types
    assert TokenType.RBRACKET in types


def test_list_literal_and_index_ast():
    statements = _parse("add xs = [1, 2]; say xs[0]; xs[1] = 3;")

    assert statements[0] == AddStatement(
        "xs",
        ListLiteral([NumberLiteral(1), NumberLiteral(2)], 1),
        1,
    )
    assert statements[1] == SayStatement(
        IndexExpr(
            _parse("say xs;")[0].expression,
            NumberLiteral(0),
            1,
        )
    )
    assert isinstance(statements[2], IndexAssignStatement)


def test_empty_list_and_trailing_comma(capsys):
    out = _run("say []; say [1, 2,];", capsys)

    assert out == "AURORA: []\nAURORA: [1, 2]\n"


def test_missing_closing_bracket_is_syntax_error():
    with pytest.raises(SyntaxError, match=r"line 1: '\]' が必要です"):
        _parse("add xs = [1, 2;")


def test_unclosed_index_in_repl_parse_is_syntax_error():
    parser = Parser(
        Lexer("xs[0").tokenize(), expression_statements=True
    )
    with pytest.raises(SyntaxError, match=r"'\]' が必要です"):
        parser.parse()


def test_index_without_assignment_is_syntax_error():
    with pytest.raises(
        SyntaxError, match="要素の書き換えには '=' が必要です"
    ):
        _parse("add xs = [1]; xs[0];")


# 📌 表示と基本操作
def test_display_formats_mixed_and_nested(capsys):
    out = _run('say [1, "卵", true, 2.5, [3, "牛乳"]];', capsys)

    assert out == 'AURORA: [1, "卵", true, 2.5, [3, "牛乳"]]\n'


def test_index_read_write_and_builtins(capsys):
    out = _run(
        'add basket = ["卵", "牛乳"];'
        'push(basket, "小麦粉");'
        "say count(basket);"
        'basket[1] = "豆乳";'
        "say basket;"
        "say pop(basket);"
        "say basket;",
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        'AURORA: ["卵", "豆乳", "小麦粉"]\n'
        "AURORA: 小麦粉\n"
        'AURORA: ["卵", "豆乳"]\n'
    )


def test_push_returns_the_list(capsys):
    out = _run("add xs = []; say push(xs, 1); say xs;", capsys)

    assert out == "AURORA: [1]\nAURORA: [1]\n"


def test_repeat_with_index_walks_every_element(capsys):
    out = _run(
        'add xs = ["a", "b", "c"]; add i = 0;'
        "repeat count(xs) { say xs[i]; i = i + 1; }",
        capsys,
    )

    assert out == "AURORA: a\nAURORA: b\nAURORA: c\n"


def test_nested_list_read_and_write(capsys):
    out = _run(
        "add grid = [[1, 2], [3, 4]];"
        "say grid[1][0];"
        "grid[0][1] = 9;"
        "say grid;",
        capsys,
    )

    assert out == "AURORA: 3\nAURORA: [[1, 9], [3, 4]]\n"


def test_index_on_literal_and_call_result(capsys):
    out = _run(
        "recipe make() { serve [10, 20]; }"
        "say [1, 2][1];"
        "say make()[0];",
        capsys,
    )

    assert out == "AURORA: 2\nAURORA: 10\n"


def test_integer_valued_float_index(capsys):
    assert _run("add xs = [1, 2]; say xs[1.0];", capsys) == "AURORA: 2\n"


# 📌 参照の受け渡し
def test_assignment_aliases_the_same_list(capsys):
    out = _run(
        "add xs = [1]; add ys = xs; push(ys, 2); say xs;", capsys
    )

    assert out == "AURORA: [1, 2]\n"


def test_recipe_argument_and_return_alias_the_same_list(capsys):
    out = _run(
        "recipe add_one(items) { push(items, 1); serve items; }"
        "add xs = [0];"
        "add ys = add_one(xs);"
        "ys[0] = 9;"
        "say xs;",
        capsys,
    )

    assert out == "AURORA: [9, 1]\n"


def test_literal_creates_a_fresh_list_each_time(capsys):
    out = _run(
        "recipe fresh() { serve [1]; }"
        "add a = fresh(); push(a, 2);"
        "say fresh();",
        capsys,
    )

    assert out == "AURORA: [1]\n"


def test_self_referencing_list_display_and_equality(capsys):
    out = _run(
        "add xs = [1]; push(xs, xs); say xs; say xs == xs;", capsys
    )

    assert out == "AURORA: [1, [...]]\nAURORA: true\n"


# 📌 結合と比較
def test_list_plus_list_makes_a_new_list(capsys):
    out = _run(
        "add a = [1]; add b = [2]; add c = a + b;"
        "push(c, 3); say a; say c;",
        capsys,
    )

    assert out == "AURORA: [1]\nAURORA: [1, 2, 3]\n"


def test_string_plus_list_uses_display_form(capsys):
    out = _run('say "中身: " + [1, "卵"]; say [1] + "!";', capsys)

    assert out == 'AURORA: 中身: [1, "卵"]\nAURORA: [1]!\n'


def test_list_equality_compares_contents_deeply(capsys):
    out = _run(
        "say [1, [2, true]] == [1, [2, true]];"
        "say [1] == [1.0];"
        "say [1] == [true];"
        "say [1] == 1;"
        "say [1] != [2];"
        "say [] == [];",
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
    )


def test_user_recipe_shadows_builtin(capsys):
    out = _run(
        "recipe count(items) { serve 99; } say count([1, 2]);", capsys
    )

    assert out == "AURORA: 99\n"


# 📌 日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("add xs = [1]; say xs[1];", "添字 1 は範囲外です（要素は 1 個です）"),
        ("add xs = [1]; say xs[-1];", "添字 -1 は範囲外です"),
        ("add xs = []; say xs[0];", "添字 0 は範囲外です（要素は 0 個です）"),
        ("add xs = [1]; say xs[0.5];", "添字は整数で書いてください"),
        ('add xs = [1]; say xs["0"];', "添字は数値で書いてください"),
        ("add xs = [1]; say xs[true];", "添字は数値で書いてください"),
        ("add x = 1; say x[0];", "添字で取り出せるのはリストだけです"),
        ('say "abc"[0];', "添字で取り出せるのはリストだけです"),
        ("add xs = [1]; xs[1] = 2;", "添字 1 は範囲外です"),
        ("add x = 1; x[0] = 2;", "添字で取り出せるのはリストだけです"),
        ("say count(1);", "count に渡せるのはリストだけです"),
        ("say push(1, 2);", "push に渡せるのはリストだけです"),
        ("say pop([]);", "空のリストから pop はできません"),
        ("say count();", "count の引数は 1 個ですが、0 個渡されています"),
        ("say push([1]);", "push の引数は 2 個ですが、1 個渡されています"),
        ("say pop([1], 2);", "pop の引数は 1 個ですが、2 個渡されています"),
        ("say [1] + 2;", "リストに足せるのはリストか文字列だけです"),
        ("say [1] - [2];", "計算できるのは数値だけです"),
        ("say [1] < [2];", "比べられるのは数値だけです"),
        ("if [1] { say 1; }", "if の条件は true か false で書いてください"),
    ],
)
def test_list_errors_are_japanese_with_line(source, message):
    with pytest.raises(RuntimeError, match="line 1: "):
        Evaluator().evaluate(_parse(source))
    try:
        Evaluator().evaluate(_parse(source))
    except RuntimeError as error:
        assert message in str(error)


def test_index_assign_validates_before_evaluating_value(capsys):
    # 🧺 範囲外なら右辺の ask は実行されない（入力を消費しない）。
    evaluator = Evaluator(
        input_fn=lambda prompt: pytest.fail("ask が実行された")
    )
    with pytest.raises(RuntimeError, match="範囲外"):
        evaluator.evaluate(
            _parse('add xs = [1]; xs[5] = ask "値？";')
        )


# 📌 対話モードと E2E
def test_repl_multiline_list_and_index_assign(capsys):
    out = _run_repl("add xs = [1,\n2]\nxs[0] = 9\nxs\n:quit", capsys)

    assert "[9, 2]" in out


def test_repl_index_expression_displays_value(capsys):
    out = _run_repl("add xs = [10, 20]\nxs[1]\n:quit", capsys)

    assert "20" in out


def test_e2e_list_program(tmp_path):
    program = tmp_path / "list.asl"
    program.write_text(
        'add basket = ["卵"];\npush(basket, "牛乳");\nsay basket;\n',
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == 'AURORA: ["卵", "牛乳"]\n'
    assert result.stderr == ""


def test_e2e_index_error_has_no_traceback(tmp_path):
    program = tmp_path / "bad.asl"
    program.write_text("add xs = [1];\nsay xs[2];\n", encoding="utf-8")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert "添字 2 は範囲外です" in result.stderr
    assert "Traceback" not in result.stderr
