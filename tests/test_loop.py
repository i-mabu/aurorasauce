"""Phase 8「条件繰り返しと中断・継続」のテスト。

while は条件が成り立つ間繰り返し、条件は毎回評価する。
break / continue は repeat / while の一番内側だけに効き、
繰り返しの外では構文エラー。while には無限ループへの備えとして
上限回数があり、超えると日本語の実行エラーになる。
"""

import pytest

from asl.ast import (
    BreakStatement,
    ContinueStatement,
    Identifier,
    NumberLiteral,
    SayStatement,
    WhileStatement,
)
from asl.cli import _is_incomplete, run_repl
from asl.evaluator import AslRuntimeError, Evaluator
from asl.lexer import Lexer
from asl.parser import Parser
from asl.tokens import TokenType


def _parse(source: str):
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, answers: list[str] | None = None) -> Evaluator:
    remaining = iter(answers or [])

    def _input(prompt: str) -> str:
        try:
            return next(remaining)
        except StopIteration:
            raise EOFError from None

    evaluator = Evaluator(input_fn=_input)
    evaluator.evaluate(_parse(source))
    return evaluator


# 📌 字句・構文
def test_while_break_continue_are_keywords():
    tokens = Lexer("while true { break; continue; }").tokenize()

    assert tokens[0].type is TokenType.WHILE
    assert tokens[3].type is TokenType.BREAK
    assert tokens[5].type is TokenType.CONTINUE


def test_while_statement_ast():
    (statement,) = _parse("while ready { say 1; }")

    assert isinstance(statement, WhileStatement)
    assert statement.condition == Identifier("ready", 1)
    assert statement.body == [SayStatement(NumberLiteral(1))]
    assert statement.line == 1


def test_break_continue_statement_ast():
    (statement,) = _parse("repeat 1 { break; continue; }")

    assert statement.body == [BreakStatement(1), ContinueStatement(1)]


@pytest.mark.parametrize("word", ["while", "break", "continue"])
def test_loop_words_cannot_be_variables(word: str):
    with pytest.raises(SyntaxError):
        _parse(f"add {word} = 1;")


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("while true", "条件の後に '{' が必要です"),
        ("while true say 1; }", "条件の後に '{' が必要です"),
        ("break;", "break は繰り返し（repeat / while）の中で"),
        ("continue;", "continue は繰り返し（repeat / while）の中で"),
        (
            "if true { break; }",
            "break は繰り返し（repeat / while）の中で",
        ),
        (
            "try { break; } rescue { say 1; }",
            "break は繰り返し（repeat / while）の中で",
        ),
        (
            "recipe f() { continue; serve 1; }",
            "continue は繰り返し（repeat / while）の中で",
        ),
        ("repeat 1 { break }", "';' が必要です"),
        ("repeat 1 { continue 1; }", "';' が必要です"),
    ],
)
def test_loop_syntax_errors_are_japanese(source: str, message: str):
    with pytest.raises(SyntaxError, match=message):
        _parse(source)


def test_recipe_definition_inside_while_is_rejected():
    with pytest.raises(
        SyntaxError, match="recipe はプログラムの一番外側で定義してください"
    ):
        _parse("while true { recipe f() { serve 1; } break; }")


# 📌 while の基本
def test_while_repeats_until_condition_fails(capsys):
    _run(
        "add salt = 0;\n"
        "while salt < 3 { salt = salt + 1; say salt; }\n"
        'say "整った";'
    )

    assert capsys.readouterr().out == (
        "AURORA: 1\nAURORA: 2\nAURORA: 3\nAURORA: 整った\n"
    )


def test_while_false_at_first_runs_zero_times(capsys):
    _run('while false { say "出ない"; } say "後";')

    assert capsys.readouterr().out == "AURORA: 後\n"


def test_while_condition_is_reevaluated_each_time(capsys):
    _run(
        "add pantry = [1, 2, 3];\n"
        "while count(pantry) > 0 { say pop(pantry); }"
    )

    assert capsys.readouterr().out == "AURORA: 3\nAURORA: 2\nAURORA: 1\n"


@pytest.mark.parametrize("condition", ["1", '"yes"', "[true]", "0"])
def test_while_condition_must_be_bool(condition: str):
    with pytest.raises(
        AslRuntimeError,
        match="while の条件は true か false で書いてください",
    ):
        _run(f"while {condition} {{ say 1; }}")


def test_while_condition_type_checked_every_iteration():
    with pytest.raises(
        AslRuntimeError,
        match="while の条件は true か false で書いてください",
    ):
        _run("add ready = true;\nwhile ready { ready = 1; }")


def test_while_with_ask_until_answer(capsys):
    _run(
        'add answer = "";\n'
        'while answer != "はい" { answer = ask "できましたか？ "; }\n'
        'say "完成";',
        ["まだ", "はい"],
    )

    # 💬 差し込んだ入力関数では質問は表示されない。
    assert capsys.readouterr().out == "AURORA: 完成\n"


# 📌 break / continue
def test_break_leaves_while_true(capsys):
    _run(
        "add remaining = 2;\n"
        "while true {"
        "  if remaining == 0 { break; }"
        "  say remaining;"
        "  remaining = remaining - 1;"
        "}\n"
        'say "完成";'
    )

    assert capsys.readouterr().out == "AURORA: 2\nAURORA: 1\nAURORA: 完成\n"


def test_break_in_repeat(capsys):
    _run(
        "add spoon = 0;\n"
        "repeat 5 { spoon = spoon + 1;"
        "  if spoon == 3 { break; }"
        "  say spoon;"
        "}"
    )

    assert capsys.readouterr().out == "AURORA: 1\nAURORA: 2\n"


def test_continue_skips_to_next_repeat(capsys):
    _run(
        "add spoon = 0;\n"
        "repeat 4 { spoon = spoon + 1;"
        "  if spoon == 2 { continue; }"
        "  say spoon;"
        "}"
    )

    assert capsys.readouterr().out == "AURORA: 1\nAURORA: 3\nAURORA: 4\n"


def test_continue_in_while_reevaluates_condition(capsys):
    _run(
        "add i = 0;\n"
        "while i < 4 { i = i + 1;"
        "  if i == 2 { continue; }"
        "  say i;"
        "}"
    )

    assert capsys.readouterr().out == "AURORA: 1\nAURORA: 3\nAURORA: 4\n"


def test_break_only_leaves_innermost_loop(capsys):
    _run(
        "add outer = 0;\n"
        "add inner = 0;\n"
        "repeat 2 { outer = outer + 1; inner = 0;"
        "  while true { inner = inner + 1;"
        "    if inner == 2 { break; }"
        "    say outer;"
        "  }"
        '  say "外側は続く";'
        "}"
    )

    assert capsys.readouterr().out == (
        "AURORA: 1\nAURORA: 外側は続く\n"
        "AURORA: 2\nAURORA: 外側は続く\n"
    )


def test_continue_only_skips_innermost_loop(capsys):
    _run(
        "add total = 0;\n"
        "add inner = 0;\n"
        "repeat 2 { inner = 0;"
        "  repeat 3 { inner = inner + 1;"
        "    if inner == 2 { continue; }"
        "    total = total + 1;"
        "  }"
        "}\n"
        "say total;"
    )

    assert capsys.readouterr().out == "AURORA: 4\n"


# 📌 try / rescue・serve との組み合わせ
def test_break_inside_try_is_not_rescued(capsys):
    _run(
        "add i = 0;\n"
        "while true { i = i + 1;"
        '  try { if i == 2 { break; } say i; } rescue { say "ng"; }'
        "}\n"
        'say "抜けた";'
    )

    assert capsys.readouterr().out == "AURORA: 1\nAURORA: 抜けた\n"


def test_continue_inside_try_is_not_rescued(capsys):
    _run(
        "add i = 0;\n"
        "repeat 3 { i = i + 1;"
        '  try { if i == 2 { continue; } say i; } rescue { say "ng"; }'
        "}"
    )

    assert capsys.readouterr().out == "AURORA: 1\nAURORA: 3\n"


def test_break_in_rescue_leaves_loop(capsys):
    _run(
        "add i = 0;\n"
        "while true { i = i + 1;"
        "  try { say 10 / (2 - i); } rescue { break; }"
        "}\n"
        "say i;"
    )

    assert capsys.readouterr().out == "AURORA: 10.0\nAURORA: 2\n"


def test_error_in_while_stops_and_rescues(capsys):
    _run(
        "add i = 0;\n"
        "try { while true { i = i + 1; say 10 / (2 - i); } } "
        'rescue { say "止まった"; }\n'
        "say i;"
    )

    assert capsys.readouterr().out == (
        "AURORA: 10.0\nAURORA: 止まった\nAURORA: 2\n"
    )


def test_serve_inside_while_leaves_recipe(capsys):
    _run(
        "recipe find(limit) {"
        "  add i = 0;"
        "  while true { i = i + 1;"
        "    if i >= limit { serve i; }"
        "  }"
        "}\n"
        "say find(3);"
    )

    assert capsys.readouterr().out == "AURORA: 3\n"


def test_break_inside_recipe_loop_does_not_leave_caller(capsys):
    _run(
        "recipe stir() {"
        "  add i = 0;"
        "  while true { i = i + 1; if i == 2 { break; } }"
        "  serve i;"
        "}\n"
        "repeat 2 { say stir(); }"
    )

    assert capsys.readouterr().out == "AURORA: 2\nAURORA: 2\n"


def test_stray_break_ast_is_japanese_runtime_error():
    evaluator = Evaluator()

    with pytest.raises(
        AslRuntimeError,
        match="break / continue は繰り返し（repeat / while）の中で",
    ):
        evaluator.evaluate([BreakStatement(3)])


def test_stray_continue_in_recipe_ast_does_not_escape():
    evaluator = Evaluator()
    evaluator.evaluate(_parse("recipe f() { serve 1; }"))
    # 🔁 AST を直接差し替えた形でも、呼び出し元の繰り返しへは漏れない。
    evaluator.recipes["f"] = evaluator.recipes["f"].__class__(
        name="f",
        parameters=[],
        body=[ContinueStatement(1)],
        line=1,
    )

    with pytest.raises(
        AslRuntimeError,
        match="break / continue は繰り返し（repeat / while）の中で",
    ):
        evaluator.evaluate(_parse("repeat 1 { say f(); }"))


# 📌 無限ループへの備え
def test_while_limit_is_japanese_runtime_error(monkeypatch):
    monkeypatch.setattr("asl.evaluator._WHILE_LIMIT", 5)

    with pytest.raises(
        AslRuntimeError, match="while の繰り返しが 5 回を超えました"
    ):
        _run("while true { }")


def test_while_limit_counts_iterations_not_condition_checks(monkeypatch, capsys):
    monkeypatch.setattr("asl.evaluator._WHILE_LIMIT", 3)

    _run("add i = 0;\nwhile i < 3 { i = i + 1; }\nsay i;")

    assert capsys.readouterr().out == "AURORA: 3\n"


def test_while_limit_can_be_rescued(monkeypatch, capsys):
    monkeypatch.setattr("asl.evaluator._WHILE_LIMIT", 5)

    _run(
        'try { while true { } } rescue problem { say problem; }\n'
        'say "続く";'
    )

    assert capsys.readouterr().out == (
        "AURORA: line 1: while の繰り返しが 5 回を超えました"
        "（条件が変わらず、終わらなくなっていないか確かめてください）\n"
        "AURORA: 続く\n"
    )


def test_nested_while_limit_resets_each_inner_run(monkeypatch, capsys):
    monkeypatch.setattr("asl.evaluator._WHILE_LIMIT", 3)

    _run(
        "add total = 0;\n"
        "add inner = 0;\n"
        "repeat 2 { inner = 0;"
        "  while inner < 3 { inner = inner + 1; total = total + 1; }"
        "}\n"
        "say total;"
    )

    assert capsys.readouterr().out == "AURORA: 6\n"


# 📌 対話モード
@pytest.mark.parametrize(
    "source",
    [
        "while",
        "while true {",
        "while true { break;",
    ],
)
def test_repl_incomplete_while_continues(source: str):
    assert _is_incomplete(source)


def test_repl_complete_while_runs():
    assert not _is_incomplete("while false { say 1; }")


def test_repl_multiline_while_with_break(capsys):
    lines = iter(
        [
            "add i = 0;",
            "while true {",
            "  i = i + 1;",
            "  if i == 2 { break; }",
            "  say i;",
            "}",
            'say "抜けた";',
            ":quit",
        ]
    )

    def _input(prompt: str) -> str:
        print(prompt, end="")
        try:
            return next(lines)
        except StopIteration:
            raise EOFError from None

    assert run_repl(input_fn=_input) == 0
    out = capsys.readouterr().out
    assert "AURORA: 1\n" in out
    assert "AURORA: 抜けた\n" in out
