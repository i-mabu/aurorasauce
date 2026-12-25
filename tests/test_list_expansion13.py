"""Phase 157 リストの拡充 13 のテスト（#157）。

抽出・変換・集計まわりを、字句解析から評価まで通して確認する。
"""

import pytest

from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser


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


# 📌 4 等分
def test_quarters(capsys):
    out = _run(
        "say first_quarter([1, 2, 3, 4, 5, 6, 7, 8, 9]);"
        "say second_quarter([1, 2, 3, 4, 5, 6, 7, 8, 9]);"
        "say third_quarter([1, 2, 3, 4, 5, 6, 7, 8, 9]);"
        "say fourth_quarter([1, 2, 3, 4, 5, 6, 7, 8, 9]);"
        "say first_quarter([1, 2, 3, 4, 5, 6, 7, 8]);"
        "say fourth_quarter([1, 2, 3, 4, 5, 6, 7, 8]);"
        "say first_quarter([1, 2]);"
        "say second_quarter([1, 2]);"
        "say third_quarter([1, 2]);"
        "say fourth_quarter([1, 2]);"
        "say first_quarter([7]);"
        "say second_quarter([7]);"
        "say fourth_quarter([]);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 3]\n"
        "AURORA: [4, 5]\n"
        "AURORA: [6, 7]\n"
        "AURORA: [8, 9]\n"
        "AURORA: [1, 2]\n"
        "AURORA: [7, 8]\n"
        "AURORA: [1]\n"
        "AURORA: [2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [7]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 境界以上・以下の件数（境界そのものも数える）
def test_count_at_least_and_at_most(capsys):
    out = _run(
        "say count_at_least_value([1, 2, 3, 4], 2);"
        "say count_at_most_value([1, 2, 3, 4], 3);"
        "say count_at_least_value([2, 2, 2], 2);"
        "say count_at_most_value([2, 2, 2], 2);"
        "say count_at_least_value([1, 2], 5);"
        "say count_at_most_value([1, 2], 0);"
        "say count_at_least_value([], 1);"
        'say count_at_most_value([], "a");'
        'say count_at_least_value(["a", "c", "b"], "b");'
        'say count_at_most_value(["a", "c", "b"], "b");',
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
    )


# 📌 境界より上・下の位置（境界そのものは含めない）
def test_indices_above_and_below(capsys):
    out = _run(
        "say indices_above([5, 1, 3, 2, 4], 2);"
        "say indices_below([5, 1, 3, 2, 4], 4);"
        "say indices_above([2, 2], 2);"
        "say indices_below([2, 2], 2);"
        "say indices_above([], 1);"
        'say indices_below(["a", "c", "b"], "b");',
        capsys,
    )

    assert out == (
        "AURORA: [0, 2, 4]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [0]\n"
    )


# 📌 境界より上・下の要素（境界そのものは含めない）
def test_elements_above_and_below(capsys):
    out = _run(
        "say elements_above([5, 1, 3, 2, 4], 2);"
        "say elements_below([5, 1, 3, 2, 4], 4);"
        "say elements_above([2, 2], 2);"
        "say elements_below([2, 2], 2);"
        "say elements_above([], 1);"
        'say elements_above(["a", "c", "b"], "b");',
        capsys,
    )

    assert out == (
        "AURORA: [5, 3, 4]\n"
        "AURORA: [1, 3, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["c"]\n'
    )


# 📌 隣り合う大きい方・小さい方
def test_adjacent_maxima_and_minima(capsys):
    out = _run(
        "say adjacent_maxima([2, 6, 3, 3]);"
        "say adjacent_minima([2, 6, 3, 3]);"
        "say adjacent_maxima([7]);"
        "say adjacent_minima([]);"
        'say adjacent_maxima(["a", "c", "b"]);'
        'say adjacent_minima(["a", "c", "b"]);',
        capsys,
    )

    assert out == (
        "AURORA: [6, 6, 3]\n"
        "AURORA: [2, 3, 3]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["c", "c"]\n'
        'AURORA: ["a", "b"]\n'
    )


# 📌 隣り合う数値の平均
def test_adjacent_averages(capsys):
    out = _run(
        "say adjacent_averages([2, 6, 3, 3]);"
        "say adjacent_averages([1, 2]);"
        "say adjacent_averages([7]);"
        "say adjacent_averages([]);"
        "say adjacent_averages([0.1, 0.2, 0.3]);",
        capsys,
    )

    assert out == (
        "AURORA: [4.0, 4.5, 3.0]\n"
        "AURORA: [1.5]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [0.15000000000000002, 0.25]\n"
    )


# 📌 元のリストは変わらない
def test_original_list_unchanged(capsys):
    out = _run(
        "add items = [3, 1, 2];"
        "say first_quarter(items);"
        "say elements_above(items, 1);"
        "say adjacent_maxima(items);"
        "say adjacent_averages(items);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [3]\n"
        "AURORA: [3, 2]\n"
        "AURORA: [3, 2]\n"
        "AURORA: [2.0, 1.5]\n"
        "AURORA: [3, 1, 2]\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe first_quarter(items) { serve count(items); }"
        "say first_quarter([1, 2, 3]);",
        capsys,
    )

    assert out == "AURORA: 3\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("first_quarter(1)", "first_quarter に渡せるのは"),
        ("second_quarter(1)", "second_quarter に渡せるのは"),
        ("third_quarter(1)", "third_quarter に渡せるのは"),
        ("fourth_quarter(1)", "fourth_quarter に渡せるのは"),
        (
            "count_at_least_value(1, 1)",
            "count_at_least_value に渡せるのは",
        ),
        (
            'count_at_least_value([1, 2], "a")',
            "count_at_least_value の境界は",
        ),
        (
            "count_at_most_value([1, 2], true)",
            "count_at_most_value の境界は",
        ),
        (
            'count_at_most_value([1, "a"], 1)',
            "count_at_most_value できるのは",
        ),
        ("indices_above(1, 1)", "indices_above に渡せるのは"),
        (
            'indices_above([1, 2], "a")',
            "indices_above の境界は",
        ),
        (
            'indices_below([1, "a"], 1)',
            "indices_below できるのは",
        ),
        ("elements_above(1, 1)", "elements_above に渡せるのは"),
        (
            'elements_below([1, 2], "a")',
            "elements_below の境界は",
        ),
        (
            "adjacent_maxima(1)",
            "adjacent_maxima に渡せるのは",
        ),
        (
            'adjacent_maxima([1, "a"])',
            "adjacent_maxima できるのは",
        ),
        (
            "adjacent_minima([true, false])",
            "adjacent_minima できるのは",
        ),
        (
            "adjacent_averages(1)",
            "adjacent_averages に渡せるのは",
        ),
        (
            'adjacent_averages([1, "a"])',
            "adjacent_averages できるのは数値だけ",
        ),
        (
            "adjacent_averages([1, true])",
            "adjacent_averages できるのは数値だけ",
        ),
    ],
)
def test_list_expansion13_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 引数の個数違いは行番号付きエラー
def test_list_expansion13_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say first_quarter([1], [2]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say count_at_least_value([1]);", capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run("say indices_above([1], 1, 2);", capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_list_expansion13(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_quarter" in out
    assert "count_at_least_value" in out
    assert "adjacent_averages" in out
