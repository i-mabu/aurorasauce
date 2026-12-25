"""Phase 163 文字列の拡充 15 のテスト（#163）。

first_fifth_chars / second_fifth_chars /
third_fifth_chars / fourth_fifth_chars / fifth_fifth_chars /
count_lines_at_least_length / count_lines_at_most_length /
lines_longer_than / lines_shorter_than /
adjacent_line_length_maxima / adjacent_line_length_minima /
adjacent_line_length_averages / chars_at_or_above /
chars_at_or_below を、字句解析から評価・対話モードまで
通して確認する。
"""

import pytest

from asl.cli import run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 5 等分の文字
def test_fifth_chars(capsys):
    out = _run(
        'say first_fifth_chars("abcdefghijk");'
        'say second_fifth_chars("abcdefghijk");'
        'say third_fifth_chars("abcdefghijk");'
        'say fourth_fifth_chars("abcdefghijk");'
        'say fifth_fifth_chars("abcdefghijk");'
        'say first_fifth_chars("abc");'
        'say second_fifth_chars("abc");'
        'say third_fifth_chars("abc");'
        'say fourth_fifth_chars("abc");'
        'say fifth_fifth_chars("abc");'
        'say first_fifth_chars("");'
        'say fifth_fifth_chars("");'
        'add text = "あいうえおかきくけこ";'
        "say third_fifth_chars(text);"
        "say text;",
        capsys,
    )

    assert out == (
        "AURORA: abc\n"
        "AURORA: de\n"
        "AURORA: fg\n"
        "AURORA: hi\n"
        "AURORA: jk\n"
        "AURORA: a\n"
        "AURORA: b\n"
        "AURORA: c\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: おか\n"
        "AURORA: あいうえおかきくけこ\n"
    )


# 📌 長さの境界以上・以下で数える行
def test_count_lines_by_length_bound(capsys):
    out = _run(
        'say count_lines_at_least_length("a\nbb\nccc\ndddd", 2);'
        'say count_lines_at_most_length("a\nbb\nccc\ndddd", 3);'
        'say count_lines_at_least_length("a\n\nccc", 0);'
        'say count_lines_at_most_length("a\n\nccc", 0);'
        'say count_lines_at_least_length("", 0);'
        'say count_lines_at_most_length("", 0);'
        'say count_lines_at_least_length("a\r\nbb\rccc\n", 2.0);',
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
    )


# 📌 境界より長い・短い行
def test_lines_longer_and_shorter_than(capsys):
    out = _run(
        'say lines_longer_than("a\nbb\nccc\ndddd\neeeee", 2);'
        'say lines_shorter_than("a\nbb\nccc\ndddd\neeeee", 4);'
        'say lines_longer_than("a\nbb", 5);'
        'say lines_shorter_than("a\nbb", 0);'
        'say lines_longer_than("", 0);'
        'say lines_shorter_than("ccc\n\na\nbb", 3);',
        capsys,
    )

    assert out == (
        'AURORA: ["ccc", "dddd", "eeeee"]\n'
        'AURORA: ["a", "bb", "ccc"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["", "a", "bb"]\n'
    )


# 📌 隣り合う行の長さの大きい方・小さい方と平均
def test_adjacent_line_length_extremes(capsys):
    out = _run(
        'say adjacent_line_length_maxima("aa\nbbbbbb\nccc\nccc");'
        'say adjacent_line_length_minima("aa\nbbbbbb\nccc\nccc");'
        'say adjacent_line_length_averages("aa\nbbbbbb\nccc\nccc");'
        'say adjacent_line_length_averages("a\nbb");'
        'say adjacent_line_length_maxima("only");'
        'say adjacent_line_length_minima("only");'
        'say adjacent_line_length_averages("only");'
        'say adjacent_line_length_maxima("");'
        'say adjacent_line_length_minima("");'
        'say adjacent_line_length_averages("");',
        capsys,
    )

    assert out == (
        "AURORA: [6, 6, 3]\n"
        "AURORA: [2, 3, 3]\n"
        "AURORA: [4.0, 4.5, 3.0]\n"
        "AURORA: [1.5]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 境界そのものを含む上・下の文字
def test_chars_at_or_above_and_below(capsys):
    out = _run(
        'say chars_at_or_above("banana", "b");'
        'say chars_at_or_below("banana", "a");'
        'say chars_at_or_above("aAbB", "Z");'
        'say chars_at_or_below("aAbB", "Z");'
        'say chars_at_or_above("", "a");'
        'say chars_at_or_below("aaa", "a");'
        'say chars_at_or_above("あいう", "い");'
        'say chars_at_or_below("あいう", "い");',
        capsys,
    )

    assert out == (
        "AURORA: bnn\n"
        "AURORA: aaa\n"
        "AURORA: ab\n"
        "AURORA: AB\n"
        "AURORA: \n"
        "AURORA: aaa\n"
        "AURORA: いう\n"
        "AURORA: あい\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_string_expansion15(capsys):
    out = _run(
        "recipe first_fifth_chars(text) {"
        '  serve "自作";'
        "}"
        'say first_fifth_chars("abcde");',
        capsys,
    )

    assert out == "AURORA: 自作\n"


# 📌 範囲外・形違いは行番号付き日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "first_fifth_chars(1)",
            "first_fifth_chars に渡せるのは文字列だけです",
        ),
        (
            'count_lines_at_least_length("a\nbb", -1)',
            "count_lines_at_least_length の境界は 0 以上",
        ),
        (
            'count_lines_at_most_length("a\nbb", 1.5)',
            "count_lines_at_most_length の境界は整数",
        ),
        (
            'lines_longer_than("a\nbb", "x")',
            "lines_longer_than の境界は数値",
        ),
        (
            'lines_shorter_than("a\nbb", -2)',
            "lines_shorter_than の境界は 0 以上",
        ),
        (
            "adjacent_line_length_maxima(1)",
            "adjacent_line_length_maxima に渡せるのは文字列だけです",
        ),
        (
            'chars_at_or_above("banana", "ab")',
            "chars_at_or_above の境界は 1 文字",
        ),
        (
            'chars_at_or_below("banana", "")',
            "chars_at_or_below の境界は 1 文字",
        ),
        (
            'chars_at_or_above("banana", 1)',
            "chars_at_or_above に渡せるのは文字列だけです",
        ),
    ],
)
def test_string_expansion15_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 try / rescue で受け止められる
def test_string_expansion15_error_is_rescuable(capsys):
    out = _run(
        "try {"
        '  say lines_longer_than("a\nbb", -1);'
        "} rescue problem {"
        '  say "境界が違います";'
        "}",
        capsys,
    )

    assert out == "AURORA: 境界が違います\n"


# 📌 引数の個数違いは行番号付きエラー
def test_string_expansion15_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say first_fifth_chars("ab", "cd");', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say count_lines_at_least_length("a\nbb");', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say chars_at_or_above("banana", "a", "b");', capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_string_expansion15(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_fifth_chars" in out
    assert "adjacent_line_length_averages" in out
    assert "chars_at_or_above" in out
