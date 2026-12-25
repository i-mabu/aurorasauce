"""Phase 159 文字列の拡充 14 のテスト（#159）。

first_quarter_chars / second_quarter_chars /
third_quarter_chars / fourth_quarter_chars /
count_words_at_least_length / count_words_at_most_length /
words_longer_than / words_shorter_than /
adjacent_word_length_maxima / adjacent_word_length_minima /
adjacent_word_length_averages / chars_above / chars_below を、
字句解析から評価・対話モードまで通して確認する。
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


# 📌 4 等分の文字
def test_quarter_chars(capsys):
    out = _run(
        'say first_quarter_chars("abcdefghi");'
        'say second_quarter_chars("abcdefghi");'
        'say third_quarter_chars("abcdefghi");'
        'say fourth_quarter_chars("abcdefghi");'
        'say first_quarter_chars("ab");'
        'say second_quarter_chars("ab");'
        'say third_quarter_chars("ab");'
        'say fourth_quarter_chars("ab");'
        'say first_quarter_chars("");'
        'say fourth_quarter_chars("");'
        'add text = "abcdefgh";'
        "say third_quarter_chars(text);"
        "say text;",
        capsys,
    )

    assert out == (
        "AURORA: abc\n"
        "AURORA: de\n"
        "AURORA: fg\n"
        "AURORA: hi\n"
        "AURORA: a\n"
        "AURORA: b\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: ef\n"
        "AURORA: abcdefgh\n"
    )


# 📌 長さの境界以上・以下で数える単語
def test_count_words_by_length_bound(capsys):
    out = _run(
        'say count_words_at_least_length("a bb ccc dddd", 2);'
        'say count_words_at_most_length("a bb ccc dddd", 3);'
        'say count_words_at_least_length("a bb ccc", 0);'
        'say count_words_at_most_length("a bb ccc", 0);'
        'say count_words_at_least_length("", 1);'
        'say count_words_at_most_length("  ", 1);'
        'say count_words_at_least_length("a  bb	ccc", 2.0);',
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
    )


# 📌 境界より長い・短い単語
def test_words_longer_and_shorter_than(capsys):
    out = _run(
        'say words_longer_than("a bb ccc dddd eeeee", 2);'
        'say words_shorter_than("a bb ccc dddd eeeee", 4);'
        'say words_longer_than("a bb", 5);'
        'say words_shorter_than("a bb", 0);'
        'say words_longer_than("", 0);'
        'say words_shorter_than("ccc a bb", 3);',
        capsys,
    )

    assert out == (
        'AURORA: ["ccc", "dddd", "eeeee"]\n'
        'AURORA: ["a", "bb", "ccc"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["a", "bb"]\n'
    )


# 📌 隣り合う単語の長さの大きい方・小さい方と平均
def test_adjacent_word_length_extremes(capsys):
    out = _run(
        'say adjacent_word_length_maxima("aa bbbbbb ccc ccc");'
        'say adjacent_word_length_minima("aa bbbbbb ccc ccc");'
        'say adjacent_word_length_averages("aa bbbbbb ccc ccc");'
        'say adjacent_word_length_averages("a bb");'
        'say adjacent_word_length_maxima("only");'
        'say adjacent_word_length_minima("only");'
        'say adjacent_word_length_averages("only");'
        'say adjacent_word_length_maxima("");'
        'say adjacent_word_length_minima("");'
        'say adjacent_word_length_averages("");',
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


# 📌 境界より上・下の文字
def test_chars_above_and_below(capsys):
    out = _run(
        'say chars_above("banana", "a");'
        'say chars_below("banana", "n");'
        'say chars_above("aAbB", "Z");'
        'say chars_below("aAbB", "Z");'
        'say chars_above("", "a");'
        'say chars_below("aaa", "a");',
        capsys,
    )

    assert out == (
        "AURORA: bnn\n"
        "AURORA: baaa\n"
        "AURORA: ab\n"
        "AURORA: AB\n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_string_expansion14(capsys):
    out = _run(
        "recipe first_quarter_chars(text) {"
        '  serve "自作";'
        "}"
        'say first_quarter_chars("abcd");',
        capsys,
    )

    assert out == "AURORA: 自作\n"


# 📌 範囲外・形違いは行番号付き日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "first_quarter_chars(1)",
            "first_quarter_chars に渡せるのは文字列だけです",
        ),
        (
            'count_words_at_least_length("a bb", -1)',
            "count_words_at_least_length の境界は 0 以上",
        ),
        (
            'count_words_at_most_length("a bb", 1.5)',
            "count_words_at_most_length の境界は整数",
        ),
        (
            'words_longer_than("a bb", "x")',
            "words_longer_than の境界は数値",
        ),
        (
            'words_shorter_than("a bb", -2)',
            "words_shorter_than の境界は 0 以上",
        ),
        (
            "adjacent_word_length_maxima(1)",
            "adjacent_word_length_maxima に渡せるのは文字列だけです",
        ),
        (
            'chars_above("banana", "ab")',
            "chars_above の境界は 1 文字",
        ),
        (
            'chars_below("banana", "")',
            "chars_below の境界は 1 文字",
        ),
        (
            'chars_above("banana", 1)',
            "chars_above に渡せるのは文字列だけです",
        ),
    ],
)
def test_string_expansion14_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 try / rescue で受け止められる
def test_string_expansion14_error_is_rescuable(capsys):
    out = _run(
        "try {"
        '  say words_longer_than("a bb", -1);'
        "} rescue problem {"
        '  say "境界が違います";'
        "}",
        capsys,
    )

    assert out == "AURORA: 境界が違います\n"


# 📌 引数の個数違いは行番号付きエラー
def test_string_expansion14_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say first_quarter_chars("ab", "cd");', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say count_words_at_least_length("a bb");', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say chars_above("banana", "a", "b");', capsys)


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_string_expansion14(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_quarter_chars" in out
    assert "adjacent_word_length_averages" in out
    assert "chars_above" in out
