"""Phase 7「エラー処理」（try / rescue）のテスト。

受け止めるのは言語の実行エラーだけ。構文エラー・serve・Ctrl-C・
深すぎる再帰は受け止めない。エラーメッセージは rescue の名前で
文字列として受け取れ、rescue の外へは残らない。
"""

import pytest

from asl.ast import Identifier, NumberLiteral, SayStatement, StringLiteral, TryStatement
from asl.cli import _is_incomplete, run_repl
from asl.evaluator import AslRuntimeError, Evaluator, InputEndedError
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
def test_try_and_rescue_are_keywords():
    tokens = Lexer("try { } rescue problem { }").tokenize()

    assert tokens[0].type is TokenType.TRY
    assert tokens[3].type is TokenType.RESCUE


def test_try_statement_ast_with_error_name():
    (statement,) = _parse("try { say 1; } rescue problem { say problem; }")

    assert statement == TryStatement(
        body=[SayStatement(NumberLiteral(1))],
        error_name="problem",
        rescue_body=[SayStatement(Identifier("problem", 1))],
        line=1,
    )


def test_try_statement_ast_without_error_name():
    (statement,) = _parse("try { say 1; } rescue { say 2; }")

    assert isinstance(statement, TryStatement)
    assert statement.error_name is None


def test_try_and_rescue_names_cannot_be_variables():
    with pytest.raises(SyntaxError):
        _parse("add try = 1;")
    with pytest.raises(SyntaxError):
        _parse("add rescue = 1;")


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("try say 1; } rescue { }", "try の後に '{' が必要です"),
        ("try { say 1; }", "try のブロックの後に rescue が必要です"),
        ("try { say 1; } say 2;", "try のブロックの後に rescue が必要です"),
        ("try { say 1; } rescue say 2; }", "rescue の後に '{' が必要です"),
        (
            "try { say 1; } rescue problem say 2; }",
            "rescue の後に '{' が必要です",
        ),
        ("rescue { say 1; }", "文は say / add"),
    ],
)
def test_try_syntax_errors_are_japanese(source: str, message: str):
    with pytest.raises(SyntaxError, match=message):
        _parse(source)


def test_recipe_definition_inside_try_is_rejected():
    with pytest.raises(
        SyntaxError, match="recipe はプログラムの一番外側で定義してください"
    ):
        _parse("try { recipe f() { serve 1; } } rescue { say 2; }")


def test_syntax_error_inside_try_is_not_caught():
    # 🛟 構文エラーは実行前に全体で弾かれるので rescue へは進まない。
    with pytest.raises(SyntaxError, match="';' が必要です"):
        _parse('try { say "a" } rescue { say "b"; }')


# 📌 基本の受け止め
def test_success_skips_rescue(capsys):
    _run('try { say "ok"; } rescue { say "ng"; } say "after";')

    assert capsys.readouterr().out == "AURORA: ok\nAURORA: after\n"


def test_division_by_zero_is_rescued(capsys):
    _run('try { say 10 / 0; } rescue { say "0では割れません"; } say "続く";')

    assert capsys.readouterr().out == (
        "AURORA: 0では割れません\nAURORA: 続く\n"
    )


def test_error_message_is_available_as_string(capsys):
    _run(
        "try {\n  say 10 / 0;\n} rescue problem {\n  say problem;\n}"
    )

    assert capsys.readouterr().out == (
        "AURORA: line 2: 0 で割ることはできません\n"
    )


def test_number_conversion_failure_can_fall_back(capsys):
    _run(
        'add eggs = 0;\n'
        'try { eggs = number(ask "卵は何個？ "); } '
        "rescue problem { say problem; eggs = 2; }\n"
        'say "卵は" + text(eggs) + "個です";',
        ["たくさん"],
    )

    assert capsys.readouterr().out == (
        "AURORA: line 2: 'たくさん' を数値に変換できません\n"
        "AURORA: 卵は2個です\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say missing;",
        "add xs = [1]; say xs[5];",
        'add pantry = {}; say pantry["卵"];',
        "say pop([]);",
        "say missing();",
        "add x = 1; add x = 2;",
        'if 1 { say "a"; }',
        'repeat -1 { say "a"; }',
    ],
)
def test_various_runtime_errors_are_rescued(source: str, capsys):
    _run(f'try {{ {source} }} rescue {{ say "受け止めた"; }}')

    assert capsys.readouterr().out == "AURORA: 受け止めた\n"


def test_effects_before_error_remain(capsys):
    _run(
        "add total = 0;\n"
        "try { total = 10; say missing; total = 99; } "
        'rescue { say "失敗"; }\n'
        "say total;"
    )

    assert capsys.readouterr().out == "AURORA: 失敗\nAURORA: 10\n"


def test_error_in_rescue_propagates():
    with pytest.raises(
        AslRuntimeError, match="変数 'missing' は定義されていません"
    ):
        _run("try { say 1 / 0; } rescue { say missing; }")


def test_outer_try_catches_rescue_error(capsys):
    _run(
        "try {"
        "  try { say 1 / 0; } rescue { say missing; }"
        '} rescue problem { say problem; }'
    )

    assert capsys.readouterr().out == (
        "AURORA: line 1: 変数 'missing' は定義されていません\n"
    )


def test_nested_try_inner_rescue_wins(capsys):
    _run(
        'try { try { say 1 / 0; } rescue { say "内側"; } '
        'say "内側の後"; } rescue { say "外側"; }'
    )

    assert capsys.readouterr().out == "AURORA: 内側\nAURORA: 内側の後\n"


# 📌 エラー名のスコープ
def test_error_name_does_not_remain_after_rescue():
    with pytest.raises(
        AslRuntimeError, match="変数 'problem' は定義されていません"
    ):
        _run("try { say 1 / 0; } rescue problem { say problem; } say problem;")


def test_error_name_shadows_and_restores_existing_variable(capsys):
    _run(
        'add problem = "元の値";\n'
        "try { say 1 / 0; } rescue problem { say problem; }\n"
        "say problem;"
    )

    assert capsys.readouterr().out == (
        "AURORA: line 2: 0 で割ることはできません\nAURORA: 元の値\n"
    )


def test_assigning_error_name_does_not_leak(capsys):
    _run(
        'add problem = "元の値";\n'
        'try { say 1 / 0; } rescue problem { problem = "書き換え"; }\n'
        "say problem;"
    )

    assert capsys.readouterr().out == "AURORA: 元の値\n"


def test_error_name_restored_when_rescue_serves(capsys):
    _run(
        'add problem = "元の値";\n'
        "recipe f() {"
        "  try { say 1 / 0; } rescue problem { serve problem; }"
        "  serve \"出ない\";"
        "}\n"
        "say f();\n"
        "say problem;"
    )

    assert capsys.readouterr().out == (
        "AURORA: line 2: 0 で割ることはできません\nAURORA: 元の値\n"
    )


def test_nested_same_error_name_restores_outer(capsys):
    _run(
        "try { say missing; } rescue problem {"
        "  say problem;"
        "  try { say 1 / 0; } rescue problem { say problem; }"
        "  say problem;"
        "}"
    )

    assert capsys.readouterr().out == (
        "AURORA: line 1: 変数 'missing' は定義されていません\n"
        "AURORA: line 1: 0 で割ることはできません\n"
        "AURORA: line 1: 変数 'missing' は定義されていません\n"
    )


# 📌 repeat / recipe / serve との組み合わせ
def test_error_stops_repeat_and_rescues(capsys):
    _run(
        "add i = 0;\n"
        "try { repeat 3 { i = i + 1; say 10 / (2 - i); } } "
        'rescue { say "止まった"; }\n'
        "say i;"
    )

    assert capsys.readouterr().out == (
        "AURORA: 10.0\nAURORA: 止まった\nAURORA: 2\n"
    )


def test_try_inside_repeat_continues_each_iteration(capsys):
    _run(
        "add i = 0;\n"
        "repeat 3 {"
        "  i = i + 1;"
        '  try { say 10 / (2 - i); } rescue { say "割れない"; }'
        "}"
    )

    assert capsys.readouterr().out == (
        "AURORA: 10.0\nAURORA: 割れない\nAURORA: -10.0\n"
    )


def test_recipe_error_is_caught_by_caller(capsys):
    _run(
        "recipe divide(total, people) { serve total / people; }\n"
        'try { say divide(10, 0); } rescue { say "分け直します"; }\n'
        "say divide(10, 2);"
    )

    assert capsys.readouterr().out == (
        "AURORA: 分け直します\nAURORA: 5.0\n"
    )


def test_try_inside_recipe_can_serve_fallback(capsys):
    _run(
        "recipe eggs_of(text_value) {"
        "  try { serve number(text_value); } rescue { serve 2; }"
        "}\n"
        'say eggs_of("3");\n'
        'say eggs_of("たくさん");'
    )

    assert capsys.readouterr().out == "AURORA: 3\nAURORA: 2\n"


def test_serve_inside_try_is_not_an_error(capsys):
    _run(
        "recipe f() {"
        '  try { serve "完成"; } rescue { serve "失敗"; }'
        "}\n"
        "say f();"
    )

    assert capsys.readouterr().out == "AURORA: 完成\n"


def test_try_inside_if_and_repeat_in_recipe(capsys):
    _run(
        "recipe f(n) {"
        "  repeat 2 {"
        "    if n >= 0 {"
        "      try { serve 10 / n; } rescue { serve 0; }"
        "    }"
        "  }"
        "  serve -1;"
        "}\n"
        "say f(0);\n"
        "say f(2);"
    )

    assert capsys.readouterr().out == "AURORA: 0\nAURORA: 5.0\n"


# 📌 ask の入力終了
def test_ask_eof_is_rescued(capsys):
    _run(
        'add name = "名無し";\n'
        'try { name = ask "名前は？"; } '
        'rescue problem { say problem; }\n'
        'say "こんにちは、" + name;',
        [],
    )

    assert capsys.readouterr().out == (
        "AURORA: line 2: 入力が終わりました"
        "（ask に答える入力がありません）\n"
        "AURORA: こんにちは、名無し\n"
    )


def test_ask_eof_without_try_still_raises():
    with pytest.raises(InputEndedError, match="入力が終わりました"):
        _run('add name = ask "名前は？";', [])


def test_keyboard_interrupt_is_not_rescued():
    def _interrupt(prompt: str) -> str:
        raise KeyboardInterrupt

    evaluator = Evaluator(input_fn=_interrupt)
    with pytest.raises(KeyboardInterrupt):
        evaluator.evaluate(
            _parse('try { say ask "名前は？"; } rescue { say "ng"; }')
        )


def test_deep_recursion_is_not_rescued():
    with pytest.raises(RecursionError):
        _run(
            "recipe loop() { serve loop(); }\n"
            'try { say loop(); } rescue { say "ng"; }'
        )


def test_unknown_ast_node_is_not_rescued():
    evaluator = Evaluator()
    statement = TryStatement(
        body=[object()],
        error_name=None,
        rescue_body=[SayStatement(StringLiteral("ng"))],
        line=1,
    )

    with pytest.raises(RuntimeError, match="unknown AST node"):
        evaluator.evaluate([statement])


# 📌 対話モード
@pytest.mark.parametrize(
    "source",
    [
        "try {",
        "try { say 1; }",
        "try { say 1; } rescue",
        "try { say 1; } rescue problem {",
    ],
)
def test_repl_incomplete_try_continues(source: str):
    assert _is_incomplete(source)


def test_repl_complete_try_runs():
    assert not _is_incomplete("try { say 1; } rescue { say 2; }")


def test_repl_multiline_try_rescue(capsys):
    lines = iter(
        [
            "try {",
            "  say 10 / 0;",
            "} rescue problem {",
            "  say problem;",
            "}",
            'say "続く";',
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
    assert "AURORA: line 2: 0 で割ることはできません\n" in out
    assert "AURORA: 続く\n" in out
