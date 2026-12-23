"""Phase 2d レシピ（関数）のテスト。

定義・呼び出し・引数・serve・スコープ・再帰と、学習者に向けた
日本語エラーを、字句解析から評価まで通して確認する。
"""

import pytest

from asl.ast import (
    CallExpr,
    CallStatement,
    NumberLiteral,
    RecipeDef,
    SayStatement,
    ServeStatement,
)
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser
from asl.tokens import TokenType


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


# 📌 字句解析と構文解析
def test_recipe_keywords_and_comma_tokens():
    types = [
        token.type
        for token in Lexer("recipe f(a, b) { serve a; }").tokenize()
    ]

    assert types == [
        TokenType.RECIPE,
        TokenType.IDENT,
        TokenType.LPAREN,
        TokenType.IDENT,
        TokenType.COMMA,
        TokenType.IDENT,
        TokenType.RPAREN,
        TokenType.LBRACE,
        TokenType.SERVE,
        TokenType.IDENT,
        TokenType.SEMICOLON,
        TokenType.RBRACE,
        TokenType.EOF,
    ]


def test_recipe_definition_ast():
    assert _parse("recipe double(n) { serve n * 2; }") == [
        RecipeDef(
            "double",
            ["n"],
            [
                ServeStatement(
                    _parse("say n * 2;")[0].expression,
                    1,
                )
            ],
            1,
        )
    ]


def test_call_expression_and_call_statement_ast():
    statements = _parse("say double(21); double(1);")

    assert statements[0] == SayStatement(
        CallExpr("double", [NumberLiteral(21)], 1)
    )
    assert statements[1] == CallStatement(
        CallExpr("double", [NumberLiteral(1)], 1)
    )


def test_recipe_without_parameters_parses():
    statements = _parse("recipe hello() { say \"hi\"; }")

    assert statements[0].parameters == []


def test_duplicate_parameter_is_rejected():
    with pytest.raises(SyntaxError, match="引数 'a' が重なっています"):
        _parse("recipe f(a, a) { serve a; }")


def test_nested_recipe_definition_is_rejected():
    with pytest.raises(
        SyntaxError, match="recipe はプログラムの一番外側で定義してください"
    ):
        _parse("recipe outer() { recipe inner() { serve 1; } }")


def test_recipe_inside_if_is_rejected():
    with pytest.raises(
        SyntaxError, match="recipe はプログラムの一番外側で定義してください"
    ):
        _parse("if true { recipe f() { serve 1; } }")


def test_serve_outside_recipe_is_rejected():
    with pytest.raises(
        SyntaxError, match="serve はレシピの中で使ってください"
    ):
        _parse("serve 1;")


def test_serve_inside_if_and_repeat_in_recipe_parses():
    statements = _parse(
        "recipe f(n) { repeat 2 { if n > 0 { serve n; } } serve 0; }"
    )

    assert isinstance(statements[0], RecipeDef)


def test_recipe_missing_name_is_rejected():
    with pytest.raises(SyntaxError, match="recipe の後に名前が必要です"):
        _parse("recipe (n) { serve n; }")


def test_recipe_missing_parentheses_is_rejected():
    with pytest.raises(SyntaxError, match=r"レシピ名の後に '\(' が必要です"):
        _parse("recipe f n { serve n; }")


def test_call_missing_closing_parenthesis_is_rejected():
    with pytest.raises(SyntaxError, match=r"'\)' が必要です"):
        _parse("say f(1;")


def test_call_statement_missing_semicolon_is_rejected():
    with pytest.raises(SyntaxError, match="';' が必要です"):
        _parse("f(1)")


# 📌 呼び出しと serve
def test_call_returns_served_value(capsys):
    out = _run(
        "recipe pancake(flour, eggs) { serve flour + eggs * 50; }"
        "say pancake(200, 2);",
        capsys,
    )

    assert out == "AURORA: 300\n"


def test_call_can_be_part_of_expression(capsys):
    out = _run(
        "recipe double(n) { serve n * 2; } say double(10) + double(1);",
        capsys,
    )

    assert out == "AURORA: 22\n"


def test_nested_calls(capsys):
    out = _run(
        "recipe double(n) { serve n * 2; } say double(double(5));",
        capsys,
    )

    assert out == "AURORA: 20\n"


def test_call_statement_discards_value(capsys):
    out = _run(
        'recipe greet(name) { say "こんにちは、" + name; }'
        'greet("オーロラ");',
        capsys,
    )

    assert out == "AURORA: こんにちは、オーロラ\n"


def test_call_statement_with_serve_is_allowed(capsys):
    out = _run(
        'recipe f() { say "作った"; serve 1; } f();',
        capsys,
    )

    assert out == "AURORA: 作った\n"


def test_serve_stops_recipe_execution(capsys):
    out = _run(
        'recipe f() { serve 1; say "出ない"; } say f();',
        capsys,
    )

    assert out == "AURORA: 1\n"


def test_recipe_without_serve_used_as_value_is_rejected():
    with pytest.raises(
        RuntimeError,
        match=r"line 1: レシピ 'greet' は値を返しません（serve がありません）",
    ):
        Evaluator().evaluate(
            _parse('recipe greet() { say "hi"; } say greet();')
        )


def test_undefined_recipe_is_rejected():
    with pytest.raises(
        RuntimeError, match="line 2: レシピ 'missing' は定義されていません"
    ):
        Evaluator().evaluate(_parse("add x = 1;\nsay missing(x);"))


def test_call_before_definition_is_rejected():
    with pytest.raises(
        RuntimeError, match="レシピ 'later' は定義されていません"
    ):
        Evaluator().evaluate(
            _parse("say later(); recipe later() { serve 1; }")
        )


def test_wrong_argument_count_is_rejected():
    with pytest.raises(
        RuntimeError,
        match="レシピ 'pancake' の引数は 2 個ですが、1 個渡されています",
    ):
        Evaluator().evaluate(
            _parse(
                "recipe pancake(flour, eggs) { serve flour; }"
                "say pancake(200);"
            )
        )


def test_too_many_arguments_is_rejected():
    with pytest.raises(
        RuntimeError,
        match="レシピ 'f' の引数は 0 個ですが、1 個渡されています",
    ):
        Evaluator().evaluate(_parse("recipe f() { serve 1; } say f(1);"))


def test_recipe_redefinition_is_rejected():
    with pytest.raises(
        RuntimeError, match="レシピ 'f' はすでに定義されています"
    ):
        Evaluator().evaluate(
            _parse("recipe f() { serve 1; } recipe f() { serve 2; }")
        )


def test_serve_outside_recipe_at_runtime_is_rejected():
    # 💡 Parser を通さず AST を直接渡した場合も日本語エラーになる。
    with pytest.raises(
        RuntimeError, match="line 3: serve はレシピの中で使ってください"
    ):
        Evaluator().evaluate([ServeStatement(NumberLiteral(1), 3)])


# 📌 スコープ
def test_local_variables_do_not_leak(capsys):
    with pytest.raises(
        RuntimeError, match="変数 'total' は定義されていません"
    ):
        _run(
            "recipe f() { add total = 300; serve total; }"
            "say f(); say total;",
            capsys,
        )


def test_parameters_do_not_leak(capsys):
    with pytest.raises(
        RuntimeError, match="変数 'flour' は定義されていません"
    ):
        _run(
            "recipe f(flour) { serve flour; } say f(200); say flour;",
            capsys,
        )


def test_recipe_can_read_global(capsys):
    out = _run(
        "add sugar = 100;"
        "recipe taste() { serve sugar; }"
        "say taste();",
        capsys,
    )

    assert out == "AURORA: 100\n"


def test_assignment_inside_recipe_stays_local(capsys):
    out = _run(
        "add sugar = 100;"
        "recipe adjust() { sugar = 200; serve sugar; }"
        "say adjust(); say sugar;",
        capsys,
    )

    assert out == "AURORA: 200\nAURORA: 100\n"


def test_add_inside_recipe_shadows_global(capsys):
    out = _run(
        "add sugar = 100;"
        "recipe adjust() { add sugar = 200; serve sugar; }"
        "say adjust(); say sugar;",
        capsys,
    )

    assert out == "AURORA: 200\nAURORA: 100\n"


def test_parameter_shadows_global(capsys):
    out = _run(
        "add flour = 200;"
        "recipe f(flour) { serve flour; }"
        "say f(50); say flour;",
        capsys,
    )

    assert out == "AURORA: 50\nAURORA: 200\n"


def test_assign_to_undefined_inside_recipe_is_rejected():
    with pytest.raises(
        RuntimeError, match="変数 'missing' は定義されていません"
    ):
        Evaluator().evaluate(
            _parse("recipe f() { missing = 1; } f();")
        )


def test_arguments_are_evaluated_in_caller_scope(capsys):
    out = _run(
        "add x = 10;"
        "recipe f(x) { serve x + 1; }"
        "say f(x + 5); say x;",
        capsys,
    )

    assert out == "AURORA: 16\nAURORA: 10\n"


def test_variable_and_recipe_can_share_a_name(capsys):
    out = _run(
        "add pancake = 1;"
        "recipe pancake() { serve 2; }"
        "say pancake; say pancake();",
        capsys,
    )

    assert out == "AURORA: 1\nAURORA: 2\n"


# 📌 再帰と相互呼び出し
def test_recursion(capsys):
    out = _run(
        "recipe fact(n) {"
        "  if n <= 1 { serve 1; }"
        "  serve n * fact(n - 1);"
        "}"
        "say fact(5);",
        capsys,
    )

    assert out == "AURORA: 120\n"


def test_mutual_recursion(capsys):
    out = _run(
        "recipe is_even(n) {"
        "  if n == 0 { serve true; }"
        "  serve is_odd(n - 1);"
        "}"
        "recipe is_odd(n) {"
        "  if n == 0 { serve false; }"
        "  serve is_even(n - 1);"
        "}"
        "say is_even(4); say is_odd(4);",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\n"


def test_recipe_can_call_earlier_recipe(capsys):
    out = _run(
        "recipe double(n) { serve n * 2; }"
        "recipe quadruple(n) { serve double(double(n)); }"
        "say quadruple(3);",
        capsys,
    )

    assert out == "AURORA: 12\n"
