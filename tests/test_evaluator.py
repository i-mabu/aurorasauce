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
from asl.evaluator import Evaluator


def _run(statements: list[object], capsys) -> str:
    Evaluator().evaluate(statements)
    return capsys.readouterr().out


def test_say_prints_with_aurora_prefix(capsys):
    out = _run([SayStatement(StringLiteral("Hello"))], capsys)

    assert out == "AURORA: Hello\n"


def test_unknown_statement_node_is_rejected():
    with pytest.raises(RuntimeError, match="unknown AST node"):
        Evaluator().evaluate([object()])


def test_unknown_expression_node_is_rejected():
    with pytest.raises(RuntimeError, match="unknown AST node"):
        Evaluator().evaluate([SayStatement(object())])


def test_add_then_say_variable(capsys):
    out = _run(
        [
            AddStatement("sugar", NumberLiteral(100), 1),
            SayStatement(Identifier("sugar", 2)),
        ],
        capsys,
    )

    assert out == "AURORA: 100\n"


def test_assign_updates_variable(capsys):
    out = _run(
        [
            AddStatement("sugar", NumberLiteral(100), 1),
            AssignStatement("sugar", NumberLiteral(150), 2),
            SayStatement(Identifier("sugar", 3)),
        ],
        capsys,
    )

    assert out == "AURORA: 150\n"


def test_arithmetic_results(capsys):
    out = _run(
        [
            SayStatement(
                BinaryExpr(
                    BinaryExpr(NumberLiteral(1), "+", NumberLiteral(2), 1),
                    "*",
                    NumberLiteral(3),
                    1,
                )
            ),
            SayStatement(BinaryExpr(NumberLiteral(10), "/", NumberLiteral(4), 2)),
            SayStatement(BinaryExpr(NumberLiteral(7), "-", NumberLiteral(2), 3)),
        ],
        capsys,
    )

    assert out == "AURORA: 9\nAURORA: 2.5\nAURORA: 5\n"


def test_string_concatenation_with_number(capsys):
    out = _run(
        [
            AddStatement("total", NumberLiteral(200), 1),
            SayStatement(
                BinaryExpr(
                    BinaryExpr(
                        StringLiteral("合計: "), "+", Identifier("total", 2), 2
                    ),
                    "+",
                    StringLiteral("g"),
                    2,
                )
            ),
        ],
        capsys,
    )

    assert out == "AURORA: 合計: 200g\n"


def test_number_plus_string_also_concatenates(capsys):
    out = _run(
        [SayStatement(BinaryExpr(NumberLiteral(5), "+", StringLiteral("g"), 1))],
        capsys,
    )

    assert out == "AURORA: 5g\n"


def test_undefined_variable_is_rejected():
    with pytest.raises(
        RuntimeError, match="line 3: 変数 'sugar' は定義されていません"
    ):
        Evaluator().evaluate([SayStatement(Identifier("sugar", 3))])


def test_assign_to_undefined_variable_is_rejected():
    with pytest.raises(RuntimeError, match="変数 'sugar' は定義されていません"):
        Evaluator().evaluate([AssignStatement("sugar", NumberLiteral(1), 2)])


def test_redefine_with_add_is_rejected():
    statements = [
        AddStatement("sugar", NumberLiteral(100), 1),
        AddStatement("sugar", NumberLiteral(200), 2),
    ]

    with pytest.raises(RuntimeError, match="変数 'sugar' はすでに定義されています"):
        Evaluator().evaluate(statements)


def test_division_by_zero_is_rejected():
    statements = [
        SayStatement(BinaryExpr(NumberLiteral(1), "/", NumberLiteral(0), 1))
    ]

    with pytest.raises(RuntimeError, match="0 で割ることはできません"):
        Evaluator().evaluate(statements)


def test_unknown_operator_is_rejected():
    statements = [
        SayStatement(BinaryExpr(NumberLiteral(1), "**", NumberLiteral(2), 1))
    ]

    with pytest.raises(RuntimeError, match=r"知らない演算子 '\*\*'"):
        Evaluator().evaluate(statements)


def test_if_runs_then_branch(capsys):
    out = _run(
        [
            IfStatement(
                BoolLiteral(True),
                [SayStatement(StringLiteral("はい"))],
                [SayStatement(StringLiteral("いいえ"))],
                1,
            )
        ],
        capsys,
    )

    assert out == "AURORA: はい\n"


def test_if_runs_else_branch(capsys):
    out = _run(
        [
            IfStatement(
                BoolLiteral(False),
                [SayStatement(StringLiteral("はい"))],
                [SayStatement(StringLiteral("いいえ"))],
                1,
            )
        ],
        capsys,
    )

    assert out == "AURORA: いいえ\n"


def test_if_without_else_runs_nothing(capsys):
    statement = IfStatement(
        BoolLiteral(False), [SayStatement(StringLiteral("はい"))], None, 1
    )
    out = _run([statement], capsys)

    assert out == ""


def test_non_bool_condition_is_rejected():
    statements = [
        IfStatement(NumberLiteral(1), [SayStatement(StringLiteral("はい"))], None, 2)
    ]

    with pytest.raises(
        RuntimeError, match="line 2: if の条件は true か false で書いてください"
    ):
        Evaluator().evaluate(statements)


def test_numeric_comparisons(capsys):
    out = _run(
        [
            SayStatement(BinaryExpr(NumberLiteral(3), "<", NumberLiteral(5), 1)),
            SayStatement(BinaryExpr(NumberLiteral(5), "<=", NumberLiteral(5), 2)),
            SayStatement(BinaryExpr(NumberLiteral(5), ">", NumberLiteral(3), 3)),
            SayStatement(BinaryExpr(NumberLiteral(3), ">=", NumberLiteral(5), 4)),
            SayStatement(BinaryExpr(NumberLiteral(5), "==", NumberLiteral(5), 5)),
            SayStatement(BinaryExpr(NumberLiteral(5), "!=", NumberLiteral(5), 6)),
        ],
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


def test_string_equality(capsys):
    out = _run(
        [
            SayStatement(BinaryExpr(StringLiteral("a"), "==", StringLiteral("a"), 1)),
            SayStatement(BinaryExpr(StringLiteral("a"), "!=", StringLiteral("b"), 2)),
        ],
        capsys,
    )

    assert out == "AURORA: true\nAURORA: true\n"


def test_ordering_bool_is_rejected():
    statements = [
        SayStatement(BinaryExpr(BoolLiteral(True), "<", NumberLiteral(2), 1))
    ]

    with pytest.raises(RuntimeError, match="比べられるのは数値だけです"):
        Evaluator().evaluate(statements)


def test_ordering_strings_is_rejected():
    statements = [
        SayStatement(BinaryExpr(StringLiteral("a"), "<", StringLiteral("b"), 1))
    ]

    with pytest.raises(RuntimeError, match="比べられるのは数値だけです"):
        Evaluator().evaluate(statements)


def test_bool_prints_as_true_false(capsys):
    out = _run(
        [SayStatement(BoolLiteral(True)), SayStatement(BoolLiteral(False))],
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\n"


def test_repeat_runs_body(capsys):
    out = _run(
        [
            RepeatStatement(
                NumberLiteral(3), [SayStatement(StringLiteral("かき混ぜる"))], 1
            )
        ],
        capsys,
    )

    assert out == "AURORA: かき混ぜる\n" * 3


def test_repeat_zero_times(capsys):
    out = _run(
        [RepeatStatement(NumberLiteral(0), [SayStatement(StringLiteral("出ない"))], 1)],
        capsys,
    )

    assert out == ""


def test_repeat_variable_count(capsys):
    out = _run(
        [
            AddStatement("times", NumberLiteral(2), 1),
            RepeatStatement(
                Identifier("times", 2), [SayStatement(StringLiteral("もう一度"))], 2
            ),
        ],
        capsys,
    )

    assert out == "AURORA: もう一度\nAURORA: もう一度\n"


def test_repeat_expression_count(capsys):
    out = _run(
        [
            RepeatStatement(
                BinaryExpr(NumberLiteral(1), "+", NumberLiteral(1), 1),
                [SayStatement(StringLiteral("a"))],
                1,
            )
        ],
        capsys,
    )

    assert out == "AURORA: a\nAURORA: a\n"


def test_repeat_whole_float_count_is_allowed(capsys):
    out = _run(
        [RepeatStatement(NumberLiteral(3.0), [SayStatement(StringLiteral("f"))], 1)],
        capsys,
    )

    assert out == "AURORA: f\n" * 3


def test_negative_repeat_is_rejected():
    statements = [
        RepeatStatement(NumberLiteral(-1), [SayStatement(StringLiteral("a"))], 1)
    ]

    with pytest.raises(RuntimeError, match="repeat の回数は 0 以上で書いてください"):
        Evaluator().evaluate(statements)


def test_fractional_repeat_is_rejected():
    statements = [
        RepeatStatement(NumberLiteral(2.5), [SayStatement(StringLiteral("a"))], 1)
    ]

    with pytest.raises(RuntimeError, match="repeat の回数は整数で書いてください"):
        Evaluator().evaluate(statements)


def test_string_repeat_is_rejected():
    statements = [
        RepeatStatement(StringLiteral("3"), [SayStatement(StringLiteral("a"))], 1)
    ]

    with pytest.raises(RuntimeError, match="repeat の回数は数値で書いてください"):
        Evaluator().evaluate(statements)


def test_bool_repeat_is_rejected():
    statements = [
        RepeatStatement(BoolLiteral(True), [SayStatement(StringLiteral("a"))], 1)
    ]

    with pytest.raises(RuntimeError, match="repeat の回数は数値で書いてください"):
        Evaluator().evaluate(statements)


def test_arithmetic_with_bool_is_rejected():
    statements = [
        SayStatement(BinaryExpr(BoolLiteral(True), "+", NumberLiteral(1), 1))
    ]

    with pytest.raises(RuntimeError, match="計算できるのは数値だけです"):
        Evaluator().evaluate(statements)


def test_arithmetic_with_string_minus_is_rejected():
    statements = [
        SayStatement(BinaryExpr(StringLiteral("a"), "-", StringLiteral("b"), 1))
    ]

    with pytest.raises(RuntimeError, match="計算できるのは数値だけです"):
        Evaluator().evaluate(statements)


def test_bool_and_number_are_distinct_in_equality(capsys):
    out = _run(
        [
            SayStatement(BinaryExpr(NumberLiteral(1), "==", BoolLiteral(True), 1)),
            SayStatement(BinaryExpr(NumberLiteral(0), "==", BoolLiteral(False), 1)),
            SayStatement(BinaryExpr(NumberLiteral(1), "!=", BoolLiteral(True), 1)),
            SayStatement(BinaryExpr(BoolLiteral(True), "==", BoolLiteral(True), 1)),
        ],
        capsys,
    )

    assert out == (
        "AURORA: false\n" "AURORA: false\n" "AURORA: true\n" "AURORA: true\n"
    )


def test_int_and_float_compare_equal(capsys):
    out = _run(
        [SayStatement(BinaryExpr(NumberLiteral(1), "==", NumberLiteral(1.0), 1))],
        capsys,
    )

    assert out == "AURORA: true\n"


def test_infinite_repeat_count_is_rejected():
    statements = [
        RepeatStatement(
            NumberLiteral(float("inf")), [SayStatement(StringLiteral("a"))], 1
        )
    ]

    with pytest.raises(RuntimeError, match="repeat の回数は整数で書いてください"):
        Evaluator().evaluate(statements)


def test_nan_repeat_count_is_rejected():
    statements = [
        RepeatStatement(
            NumberLiteral(float("nan")), [SayStatement(StringLiteral("a"))], 1
        )
    ]

    with pytest.raises(RuntimeError, match="repeat の回数は整数で書いてください"):
        Evaluator().evaluate(statements)


def test_overflowing_division_is_rejected():
    statements = [
        SayStatement(BinaryExpr(NumberLiteral(10**400), "/", NumberLiteral(2), 1))
    ]

    with pytest.raises(RuntimeError, match="計算結果が大きすぎます"):
        Evaluator().evaluate(statements)
