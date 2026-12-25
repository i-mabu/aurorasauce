"""Phase 171 文字列の拡充 17 のテスト（#177）。

first_seventh_chars / second_seventh_chars /
third_seventh_chars / fourth_seventh_chars /
fifth_seventh_chars / sixth_seventh_chars /
seventh_seventh_chars / words_not_exactly_length /
count_words_not_exactly_length /
lines_not_exactly_length /
count_lines_not_exactly_length /
adjacent_word_length_products /
adjacent_line_length_products を、字句解析から評価・
対話モードまで通して確認する。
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


# 📌 7 等分の文字
def test_seventh_chars(capsys):
    out = _run(
        'say first_seventh_chars("abcdefghijklmnop");'
        'say second_seventh_chars("abcdefghijklmnop");'
        'say third_seventh_chars("abcdefghijklmnop");'
        'say fourth_seventh_chars("abcdefghijklmnop");'
        'say fifth_seventh_chars("abcdefghijklmnop");'
        'say sixth_seventh_chars("abcdefghijklmnop");'
        'say seventh_seventh_chars("abcdefghijklmnop");'
        'say first_seventh_chars("abcde");'
        'say fifth_seventh_chars("abcde");'
        'say sixth_seventh_chars("abcde");'
        'say seventh_seventh_chars("abcde");'
        'say first_seventh_chars("");'
        'say seventh_seventh_chars("");'
        'add text = "あいうえおかきくけこさしすせ";'
        "say fourth_seventh_chars(text);"
        "say text;",
        capsys,
    )

    assert out == (
        "AURORA: abc\n"
        "AURORA: def\n"
        "AURORA: gh\n"
        "AURORA: ij\n"
        "AURORA: kl\n"
        "AURORA: mn\n"
        "AURORA: op\n"
        "AURORA: a\n"
        "AURORA: e\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: きく\n"
        "AURORA: あいうえおかきくけこさしすせ\n"
    )


# 📌 ちょうどでない長さの単語とその件数
def test_words_not_exactly_length(capsys):
    out = _run(
        'say words_not_exactly_length("a bb ccc dd e", 2);'
        'say count_words_not_exactly_length("a bb ccc dd e", 2);'
        'say words_not_exactly_length("a bb", 0);'
        'say count_words_not_exactly_length("", 0);'
        'say words_not_exactly_length("あ いう えおか", 2.0);'
        'say count_words_not_exactly_length("a  bb\tccc", 3);',
        capsys,
    )

    assert out == (
        'AURORA: ["a", "ccc", "e"]\n'
        "AURORA: 3\n"
        'AURORA: ["a", "bb"]\n'
        "AURORA: 0\n"
        'AURORA: ["あ", "えおか"]\n'
        "AURORA: 2\n"
    )


# 📌 ちょうどでない長さの行とその件数
def test_lines_not_exactly_length(capsys):
    out = _run(
        'say lines_not_exactly_length("a\nbb\n\ndd\nccc", 2);'
        "say count_lines_not_exactly_length("
        '"a\nbb\n\ndd\nccc", 2);'
        'say lines_not_exactly_length("a\n\nccc", 0);'
        'say count_lines_not_exactly_length("", 0);'
        'say lines_not_exactly_length("a\r\nbb\rccc\n", 2.0);',
        capsys,
    )

    assert out == (
        'AURORA: ["a", "", "ccc"]\n'
        "AURORA: 3\n"
        'AURORA: ["a", "ccc"]\n'
        "AURORA: 0\n"
        'AURORA: ["a", "ccc"]\n'
    )


# 📌 隣り合う単語・行の長さの積
def test_adjacent_length_products(capsys):
    out = _run(
        'say adjacent_word_length_products("aa bbb c dddd");'
        'say adjacent_line_length_products("aa\nbbbbbb\nccc\nccc");'
        'say adjacent_word_length_products("only");'
        'say adjacent_line_length_products("only");'
        'say adjacent_word_length_products("");'
        'say adjacent_line_length_products("");',
        capsys,
    )

    assert out == (
        "AURORA: [6, 3, 4]\n"
        "AURORA: [12, 18, 9]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_string_expansion17(capsys):
    out = _run(
        "recipe first_seventh_chars(text) {"
        '  serve "自作";'
        "}"
        'say first_seventh_chars("abcdefg");',
        capsys,
    )

    assert out == "AURORA: 自作\n"


# 📌 範囲外・形違いは行番号付き日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "first_seventh_chars(1)",
            "first_seventh_chars に渡せるのは文字列だけです",
        ),
        (
            'words_not_exactly_length("a bb", -1)',
            "words_not_exactly_length の境界は 0 以上",
        ),
        (
            'count_words_not_exactly_length("a bb", 1.5)',
            "count_words_not_exactly_length の境界は整数",
        ),
        (
            'lines_not_exactly_length("a\nbb", "x")',
            "lines_not_exactly_length の境界は数値",
        ),
        (
            'count_lines_not_exactly_length("a\nbb", -2)',
            "count_lines_not_exactly_length の境界は 0 以上",
        ),
        (
            "adjacent_word_length_products(1)",
            "adjacent_word_length_products に渡せるのは文字列だけです",
        ),
        (
            "adjacent_line_length_products(1)",
            "adjacent_line_length_products に渡せるのは"
            "文字列だけです",
        ),
    ],
)
def test_string_expansion17_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 try / rescue で受け止められる
def test_string_expansion17_error_is_rescuable(capsys):
    out = _run(
        "try {"
        '  say lines_not_exactly_length("a\nbb", -1);'
        "} rescue problem {"
        '  say "境界が違います";'
        "}",
        capsys,
    )

    assert out == "AURORA: 境界が違います\n"


# 📌 引数の個数違いは行番号付きエラー
def test_string_expansion17_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say first_seventh_chars("ab", "cd");', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say words_not_exactly_length("a bb");', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run(
            'say adjacent_line_length_products("a\nbb", "ccc");',
            capsys,
        )


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_string_expansion17(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_seventh_chars" in out
    assert "words_not_exactly_length" in out
    assert "adjacent_line_length_products" in out
