import pytest

from asl.ast import (
    AddStatement,
    AssignStatement,
    BinaryExpr,
    BoolLiteral,
    Identifier,
    IfStatement,
    NumberLiteral,
    RepeatStatement,
    SayStatement,
    StringLiteral,
)
from asl.lexer import Lexer
from asl.parser import Parser


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def test_say_statement():
    statements = _parse('say "Hello";')

    assert len(statements) == 1
    assert isinstance(statements[0], SayStatement)
    assert statements[0].expression.value == "Hello"


def test_missing_semicolon_is_rejected():
    with pytest.raises(SyntaxError, match="';' が必要です"):
        _parse('say "Hello"')


def test_add_statement():
    assert _parse("add sugar = 100;") == [
        AddStatement("sugar", NumberLiteral(100), 1)
    ]


def test_assign_statement():
    assert _parse("sugar = 200;") == [
        AssignStatement("sugar", NumberLiteral(200), 1)
    ]


def test_add_without_name_is_rejected():
    with pytest.raises(SyntaxError, match="add の後に変数名が必要です"):
        _parse("add = 100;")


def test_assignment_without_equals_is_rejected():
    with pytest.raises(SyntaxError, match="'=' が必要です"):
        _parse('foo "Hello";')


def test_unknown_statement_start_is_rejected():
    with pytest.raises(
        SyntaxError, match="say / add / 代入 / if / repeat から始めてください"
    ):
        _parse("123;")


def test_multiplication_binds_tighter_than_addition():
    assert _parse("say 1 + 2 * 3;") == [
        SayStatement(
            BinaryExpr(
                NumberLiteral(1),
                "+",
                BinaryExpr(NumberLiteral(2), "*", NumberLiteral(3), 1),
                1,
            )
        )
    ]


def test_parentheses_override_precedence():
    assert _parse("say (1 + 2) * 3;") == [
        SayStatement(
            BinaryExpr(
                BinaryExpr(NumberLiteral(1), "+", NumberLiteral(2), 1),
                "*",
                NumberLiteral(3),
                1,
            )
        )
    ]


def test_float_and_identifier_in_expression():
    assert _parse("add total = sugar + 2.5;") == [
        AddStatement(
            "total",
            BinaryExpr(Identifier("sugar", 1), "+", NumberLiteral(2.5), 1),
            1,
        )
    ]


def test_unary_minus_expands_to_zero_minus():
    assert _parse("say -3;") == [
        SayStatement(BinaryExpr(NumberLiteral(0), "-", NumberLiteral(3), 1))
    ]


def test_missing_expression_is_rejected():
    with pytest.raises(SyntaxError, match="式が必要です"):
        _parse("say ;")


def test_if_statement():
    assert _parse('if sugar > 50 { say "甘い！"; }') == [
        IfStatement(
            BinaryExpr(Identifier("sugar", 1), ">", NumberLiteral(50), 1),
            [SayStatement(StringLiteral("甘い！"))],
            None,
            1,
        )
    ]


def test_if_else_statement():
    assert _parse('if sugar > 50 { say "甘い！"; } else { say "ちょうどいい"; }') == [
        IfStatement(
            BinaryExpr(Identifier("sugar", 1), ">", NumberLiteral(50), 1),
            [SayStatement(StringLiteral("甘い！"))],
            [SayStatement(StringLiteral("ちょうどいい"))],
            1,
        )
    ]


def test_nested_if():
    assert _parse('if true { if false { say "a"; } else { say "b"; } }') == [
        IfStatement(
            BoolLiteral(True),
            [
                IfStatement(
                    BoolLiteral(False),
                    [SayStatement(StringLiteral("a"))],
                    [SayStatement(StringLiteral("b"))],
                    1,
                )
            ],
            None,
            1,
        )
    ]


def test_comparison_binds_looser_than_addition():
    assert _parse("say 1 + 2 > 2;") == [
        SayStatement(
            BinaryExpr(
                BinaryExpr(NumberLiteral(1), "+", NumberLiteral(2), 1),
                ">",
                NumberLiteral(2),
                1,
            )
        )
    ]


def test_comparison_is_left_associative():
    assert _parse("say 3 > 2 > 1;") == [
        SayStatement(
            BinaryExpr(
                BinaryExpr(NumberLiteral(3), ">", NumberLiteral(2), 1),
                ">",
                NumberLiteral(1),
                1,
            )
        )
    ]


def test_missing_lbrace_is_rejected():
    with pytest.raises(SyntaxError, match="'\\{' が必要です"):
        _parse('if true say "a";')


def test_missing_rbrace_is_rejected():
    with pytest.raises(SyntaxError, match="'\\}' が必要です"):
        _parse('if true { say "a";')


def test_repeat_statement():
    assert _parse('repeat 3 { say "かき混ぜる"; }') == [
        RepeatStatement(
            NumberLiteral(3), [SayStatement(StringLiteral("かき混ぜる"))], 1
        )
    ]


def test_repeat_with_variable_count():
    assert _parse('repeat times { say "a"; }') == [
        RepeatStatement(
            Identifier("times", 1), [SayStatement(StringLiteral("a"))], 1
        )
    ]


def test_nested_repeat():
    assert _parse('repeat 2 { repeat 2 { say "a"; } }') == [
        RepeatStatement(
            NumberLiteral(2),
            [
                RepeatStatement(
                    NumberLiteral(2), [SayStatement(StringLiteral("a"))], 1
                )
            ],
            1,
        )
    ]


def test_repeat_without_count_is_rejected():
    with pytest.raises(SyntaxError, match="式が必要です"):
        _parse('repeat { say "a"; }')


def test_repeat_without_lbrace_is_rejected():
    with pytest.raises(SyntaxError, match="'\\{' が必要です"):
        _parse('repeat 3 say "a";')


def test_else_without_if_is_rejected():
    with pytest.raises(
        SyntaxError, match="say / add / 代入 / if / repeat から始めてください"
    ):
        _parse('else { say "a"; }')


def test_missing_rparen_is_rejected():
    with pytest.raises(SyntaxError, match="'\\)' が必要です"):
        _parse("say (1 + 2;")


def test_empty_block_is_allowed():
    assert _parse("if true { }") == [IfStatement(BoolLiteral(True), [], None, 1)]


def test_empty_program_parses_to_no_statements():
    assert _parse("") == []
    assert _parse("# comment only") == []


def test_too_long_integer_literal_is_rejected():
    with pytest.raises(SyntaxError, match="数値が大きすぎます"):
        _parse("say " + "1" * 5000 + ";")


def test_float_literal_overflowing_to_inf_is_rejected():
    with pytest.raises(SyntaxError, match="数値が大きすぎます"):
        _parse("say " + "9" * 400 + ".0;")
