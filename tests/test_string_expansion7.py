"""Phase 82 文字列の拡充 7 のテスト（#82）。

dot_case / train_case / reverse_words / sort_words /
nth_word / first_line / last_line / word_counts /
most_common_word / least_common_char /
average_word_length / is_anagram / hamming_distance を、
字句解析から評価・CLI・対話モードまで通して確認する。
"""

import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _error(source: str) -> str:
    with pytest.raises(RuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    return str(caught.value)


# 📌 識別子形式への変換
def test_case_conversion(capsys):
    out = _run(
        'say dot_case("eggMilk HTTPServer");'
        'say dot_case("egg milk-powder");'
        'say dot_case("");'
        'say dot_case(" -- ");'
        'say train_case("egg milk-powder");'
        'say train_case("HTTPServer");'
        'say train_case("");',
        capsys,
    )

    assert out == (
        "AURORA: egg.milk.http.server\n"
        "AURORA: egg.milk.powder\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: Egg-Milk-Powder\n"
        "AURORA: Http-Server\n"
        "AURORA: \n"
    )


# 📌 単語の並び替えと抽出
def test_word_order_and_extraction(capsys):
    out = _run(
        'say reverse_words("卵 牛乳 砂糖");'
        'say reverse_words("  egg   milk  ");'
        'say reverse_words("");'
        'say sort_words("milk egg sugar");'
        'say sort_words("牛乳 卵 牛乳");'
        'say sort_words("");'
        'say nth_word("卵 牛乳 砂糖", 1);'
        'say nth_word("卵 牛乳 砂糖", 3);',
        capsys,
    )

    assert out == (
        "AURORA: 砂糖 牛乳 卵\n"
        "AURORA: milk egg\n"
        "AURORA: \n"
        'AURORA: ["egg", "milk", "sugar"]\n'
        'AURORA: ["卵", "牛乳", "牛乳"]\n'
        "AURORA: []\n"
        "AURORA: 卵\n"
        "AURORA: 砂糖\n"
    )


# 📌 行の抽出
def test_line_extraction(capsys):
    out = _run(
        'add meals = join_lines(["朝ごはん", "", "晩ごはん"]);'
        "say first_line(meals);"
        "say last_line(meals);"
        'say first_line("卵");'
        'say last_line("卵");'
        'say first_line("");'
        'say last_line("");',
        capsys,
    )

    assert out == (
        "AURORA: 朝ごはん\n"
        "AURORA: 晩ごはん\n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 単語と文字の集計
def test_word_and_char_aggregation(capsys):
    out = _run(
        'say word_counts("卵 牛乳 卵");'
        'say word_counts("");'
        'say most_common_word("卵 牛乳 卵");'
        'say most_common_word("milk egg");'
        'say least_common_char("たまごた");'
        'say least_common_char("aab");'
        'say average_word_length("egg milk powder");'
        'say average_word_length("卵 牛乳");',
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        "AURORA: {}\n"
        "AURORA: 卵\n"
        "AURORA: milk\n"
        "AURORA: ま\n"
        "AURORA: b\n"
        "AURORA: 4.333333333333333\n"
        "AURORA: 1.5\n"
    )


# 📌 アナグラムとハミング距離
def test_anagram_and_hamming(capsys):
    out = _run(
        'say is_anagram("listen", "silent");'
        'say is_anagram("卵と牛乳", "牛乳と卵");'
        'say is_anagram("Egg", "egg");'
        'say is_anagram("egg milk", "eggmilk");'
        'say is_anagram("", "");'
        'say hamming_distance("egg", "egg");'
        'say hamming_distance("egg", "ebb");'
        'say hamming_distance("たまご", "たまね");'
        'say hamming_distance("", "");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
    )


# 📌 形の違う入力のエラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say dot_case(1);",
            "dot_case に渡せるのは文字列だけです",
        ),
        (
            "say train_case(1);",
            "train_case に渡せるのは文字列だけです",
        ),
        (
            "say reverse_words(1);",
            "reverse_words に渡せるのは文字列だけです",
        ),
        (
            "say sort_words(1);",
            "sort_words に渡せるのは文字列だけです",
        ),
        (
            'say nth_word("卵 牛乳", 0);',
            "nth_word の何番目かは 1 から 2 までで書いてください",
        ),
        (
            'say nth_word("卵 牛乳", 3);',
            "nth_word の何番目かは 1 から 2 までで書いてください",
        ),
        (
            'say nth_word("", 1);',
            "nth_word の何番目かは 1 から 0 までで書いてください",
        ),
        (
            'say nth_word("卵 牛乳", 1.5);',
            "nth_word の何番目かは整数で書いてください",
        ),
        (
            'say nth_word("卵 牛乳", "2");',
            "nth_word の何番目かは数値で書いてください",
        ),
        (
            "say first_line(1);",
            "first_line に渡せるのは文字列だけです",
        ),
        (
            "say last_line(1);",
            "last_line に渡せるのは文字列だけです",
        ),
        (
            "say word_counts(1);",
            "word_counts に渡せるのは文字列だけです",
        ),
        (
            'say most_common_word("");',
            "most_common_word は単語の無い文字列には使えません",
        ),
        (
            'say most_common_word("   ");',
            "most_common_word は単語の無い文字列には使えません",
        ),
        (
            'say least_common_char("");',
            "least_common_char は空の文字列には使えません",
        ),
        (
            'say average_word_length("");',
            "average_word_length は単語の無い文字列には使えません",
        ),
        (
            'say is_anagram("卵", 1);',
            "is_anagram に渡せるのは文字列だけです",
        ),
        (
            'say hamming_distance("egg", "eggs");',
            "hamming_distance は同じ文字数の文字列同士で"
            "書いてください",
        ),
        (
            'say hamming_distance("egg", 1);',
            "hamming_distance に渡せるのは文字列だけです",
        ),
        (
            'say dot_case("egg", "milk");',
            "dot_case の引数は 1 個ですが、2 個渡されています",
        ),
        (
            'say nth_word("卵");',
            "nth_word の引数は 2 個ですが、1 個渡されています",
        ),
    ],
)
def test_string_expansion7_errors(source, message):
    assert message in _error(source)


def test_string_expansion7_error_has_line_and_is_rescuable(capsys):
    out = _run(
        "try {\n"
        '  say nth_word("卵 牛乳", 3);\n'
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == (
        "AURORA: line 2: nth_word の何番目かは 1 から 2 までで"
        "書いてください\n"
    )


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe dot_case(text) { serve "自前"; }'
        ' recipe nth_word(text, number) { serve "自前"; }'
        ' recipe is_anagram(a, b) { serve "自前"; }'
        ' recipe hamming_distance(a, b) { serve "自前"; }'
        'say dot_case("egg milk");'
        'say nth_word("卵 牛乳", 1);'
        'say is_anagram("egg", "egg");'
        'say hamming_distance("egg", "egg");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 4


# 📌 CLI と対話モード
def test_cli_runs_phrasing_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "phrasing.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: その番目の単語はありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion7(capsys):
    lines = iter(
        [
            ":help",
            'dot_case("egg milk")',
            'nth_word("egg milk", 2)',
            'hamming_distance("egg", "ebb")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "dot_case" in out
    assert "hamming_distance" in out
    assert out.endswith("egg.milk\nmilk\n2\n")
