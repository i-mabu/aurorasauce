"""Phase 167 文字列の拡充 16 のテスト（#171）。

first_sixth_chars / second_sixth_chars /
third_sixth_chars / fourth_sixth_chars /
fifth_sixth_chars / sixth_sixth_chars /
words_exactly_length / count_words_exactly_length /
lines_exactly_length / count_lines_exactly_length /
adjacent_word_length_sums / adjacent_line_length_sums /
adjacent_line_length_differences を、字句解析から評価・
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


# 📌 6 等分の文字
def test_sixth_chars(capsys):
    out = _run(
        'say first_sixth_chars("abcdefghijklm");'
        'say second_sixth_chars("abcdefghijklm");'
        'say third_sixth_chars("abcdefghijklm");'
        'say fourth_sixth_chars("abcdefghijklm");'
        'say fifth_sixth_chars("abcdefghijklm");'
        'say sixth_sixth_chars("abcdefghijklm");'
        'say first_sixth_chars("abcd");'
        'say fourth_sixth_chars("abcd");'
        'say fifth_sixth_chars("abcd");'
        'say sixth_sixth_chars("abcd");'
        'say first_sixth_chars("");'
        'say sixth_sixth_chars("");'
        'add text = "あいうえおかきくけこさし";'
        "say third_sixth_chars(text);"
        "say text;",
        capsys,
    )

    assert out == (
        "AURORA: abc\n"
        "AURORA: de\n"
        "AURORA: fg\n"
        "AURORA: hi\n"
        "AURORA: jk\n"
        "AURORA: lm\n"
        "AURORA: a\n"
        "AURORA: d\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: おか\n"
        "AURORA: あいうえおかきくけこさし\n"
    )


# 📌 ちょうどの長さの単語とその件数
def test_words_exactly_length(capsys):
    out = _run(
        'say words_exactly_length("a bb ccc dd e", 2);'
        'say count_words_exactly_length("a bb ccc dd e", 2);'
        'say words_exactly_length("a bb", 0);'
        'say count_words_exactly_length("", 0);'
        'say words_exactly_length("あ いう えおか", 2.0);'
        'say count_words_exactly_length("a  bb\tccc", 3);',
        capsys,
    )

    assert out == (
        'AURORA: ["bb", "dd"]\n'
        "AURORA: 2\n"
        "AURORA: []\n"
        "AURORA: 0\n"
        'AURORA: ["いう"]\n'
        "AURORA: 1\n"
    )


# 📌 ちょうどの長さの行とその件数
def test_lines_exactly_length(capsys):
    out = _run(
        'say lines_exactly_length("a\nbb\n\ndd\nccc", 2);'
        'say count_lines_exactly_length("a\nbb\n\ndd\nccc", 2);'
        'say lines_exactly_length("a\n\nccc", 0);'
        'say count_lines_exactly_length("", 0);'
        'say lines_exactly_length("a\r\nbb\rccc\n", 2.0);',
        capsys,
    )

    assert out == (
        'AURORA: ["bb", "dd"]\n'
        "AURORA: 2\n"
        'AURORA: [""]\n'
        "AURORA: 0\n"
        'AURORA: ["bb"]\n'
    )


# 📌 隣り合う単語・行の長さの和と行の長さの差
def test_adjacent_length_sums_and_differences(capsys):
    out = _run(
        'say adjacent_word_length_sums("aa bbb c dddd");'
        'say adjacent_line_length_sums("aa\nbbbbbb\nccc\nccc");'
        "say adjacent_line_length_differences("
        '"aa\nbbbbbb\nccc\nccc");'
        'say adjacent_word_length_sums("only");'
        'say adjacent_line_length_sums("only");'
        'say adjacent_line_length_differences("");'
        'say adjacent_word_length_sums("");',
        capsys,
    )

    assert out == (
        "AURORA: [5, 4, 5]\n"
        "AURORA: [8, 9, 6]\n"
        "AURORA: [4, 3, 0]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 同名レシピが優先される
def test_recipe_overrides_string_expansion16(capsys):
    out = _run(
        "recipe first_sixth_chars(text) {"
        '  serve "自作";'
        "}"
        'say first_sixth_chars("abcdef");',
        capsys,
    )

    assert out == "AURORA: 自作\n"


# 📌 範囲外・形違いは行番号付き日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "first_sixth_chars(1)",
            "first_sixth_chars に渡せるのは文字列だけです",
        ),
        (
            'words_exactly_length("a bb", -1)',
            "words_exactly_length の境界は 0 以上",
        ),
        (
            'count_words_exactly_length("a bb", 1.5)',
            "count_words_exactly_length の境界は整数",
        ),
        (
            'lines_exactly_length("a\nbb", "x")',
            "lines_exactly_length の境界は数値",
        ),
        (
            'count_lines_exactly_length("a\nbb", -2)',
            "count_lines_exactly_length の境界は 0 以上",
        ),
        (
            "adjacent_word_length_sums(1)",
            "adjacent_word_length_sums に渡せるのは文字列だけです",
        ),
        (
            "adjacent_line_length_differences(1)",
            "adjacent_line_length_differences に渡せるのは"
            "文字列だけです",
        ),
    ],
)
def test_string_expansion16_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 try / rescue で受け止められる
def test_string_expansion16_error_is_rescuable(capsys):
    out = _run(
        "try {"
        '  say lines_exactly_length("a\nbb", -1);'
        "} rescue problem {"
        '  say "境界が違います";'
        "}",
        capsys,
    )

    assert out == "AURORA: 境界が違います\n"


# 📌 引数の個数違いは行番号付きエラー
def test_string_expansion16_arity(capsys):
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say first_sixth_chars("ab", "cd");', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run('say words_exactly_length("a bb");', capsys)
    with pytest.raises(RuntimeError, match="line 1"):
        _run(
            'say adjacent_line_length_sums("a\nbb", "ccc");',
            capsys,
        )


# 📌 対話モードの :help に使い方が出る
def test_repl_help_mentions_string_expansion16(capsys):
    out = _run_repl(":help\n:quit", capsys)

    assert "first_sixth_chars" in out
    assert "words_exactly_length" in out
    assert "adjacent_line_length_differences" in out
