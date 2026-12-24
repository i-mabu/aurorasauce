"""Phase 115 文字列の拡充 10 のテスト（#115）。

take_words / drop_words / take_lines / drop_lines /
reverse_lines / sort_chars / unique_words / unique_chars /
longest_line / shortest_line / line_lengths /
word_lengths / count_unique_words を、字句解析から
評価・CLI・対話モードまで通して確認する。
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


# 📌 単語の抽出
def test_take_and_drop_words(capsys):
    out = _run(
        'say take_words("egg  milk\tsugar flour", 2);'
        'say drop_words("egg  milk\tsugar flour", 2);'
        'say take_words("egg milk", 0);'
        'say drop_words("egg milk", 0);'
        'say take_words("egg milk", 9);'
        'say drop_words("egg milk", 9);'
        'say take_words("", 2);'
        'say drop_words("  ", 1);'
        'say take_words("egg milk", 1.0);',
        capsys,
    )

    assert out == (
        "AURORA: egg milk\n"
        "AURORA: sugar flour\n"
        "AURORA: \n"
        "AURORA: egg milk\n"
        "AURORA: egg milk\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: egg\n"
    )


# 📌 行の抽出と逆順
def test_take_drop_and_reverse_lines(capsys):
    out = _run(
        'add memo = join_lines(["egg", "", "milk powder", "sugar"]);'
        "say take_lines(memo, 2);"
        "say drop_lines(memo, 2);"
        "say take_lines(memo, 0);"
        "say drop_lines(memo, 0);"
        "say take_lines(memo, 9);"
        "say drop_lines(memo, 9);"
        'say take_lines("", 2);'
        'say reverse_lines(memo);'
        'say reverse_lines("");'
        'say reverse_lines("egg");',
        capsys,
    )

    assert out == (
        "AURORA: egg\n"
        "\n"
        "AURORA: milk powder\n"
        "sugar\n"
        "AURORA: \n"
        "AURORA: egg\n"
        "\n"
        "milk powder\n"
        "sugar\n"
        "AURORA: egg\n"
        "\n"
        "milk powder\n"
        "sugar\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: sugar\n"
        "milk powder\n"
        "\n"
        "egg\n"
        "AURORA: \n"
        "AURORA: egg\n"
    )


# 📌 文字の並び替えと重複の除去
def test_sort_chars_and_unique(capsys):
    out = _run(
        'say sort_chars("sugar");'
        'say sort_chars("bA a");'
        'say sort_chars("");'
        'say unique_words("egg milk egg Egg milk");'
        'say unique_words("");'
        'say unique_chars("たまごたまご");'
        'say unique_chars("aAa");'
        'say unique_chars("");',
        capsys,
    )

    assert out == (
        "AURORA: agrsu\n"
        "AURORA:  Aab\n"
        "AURORA: \n"
        'AURORA: ["egg", "milk", "Egg"]\n'
        "AURORA: []\n"
        "AURORA: たまご\n"
        "AURORA: aA\n"
        "AURORA: \n"
    )


# 📌 最長・最短の行と長さの集計
def test_line_and_word_lengths(capsys):
    out = _run(
        'add memo = join_lines(["egg", "milk powder", "sugar", "tea"]);'
        "say longest_line(memo);"
        "say shortest_line(memo);"
        'say longest_line("");'
        'say shortest_line("");'
        'add tied = join_lines(["ab", "cd", "e"]);'
        "say longest_line(tied);"
        "say shortest_line(tied);"
        "say line_lengths(memo);"
        'say line_lengths("");'
        'say word_lengths("egg  milk powder");'
        'say word_lengths("");'
        'say count_unique_words("egg milk egg Egg milk");'
        'say count_unique_words("");',
        capsys,
    )

    assert out == (
        "AURORA: milk powder\n"
        "AURORA: egg\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: ab\n"
        "AURORA: e\n"
        "AURORA: [3, 11, 5, 3]\n"
        "AURORA: []\n"
        "AURORA: [3, 4, 6]\n"
        "AURORA: []\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
    )


# 📌 形の違う入力のエラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say take_words("egg milk", -1);',
            "take_words の単語数は 0 以上で書いてください",
        ),
        (
            'say drop_words("egg milk", 1.5);',
            "drop_words の単語数は整数で書いてください",
        ),
        (
            'say take_lines("egg", -1);',
            "take_lines の行数は 0 以上で書いてください",
        ),
        (
            'say drop_lines("egg", "1");',
            "drop_lines の行数は数値で書いてください",
        ),
        (
            "say take_words(1, 1);",
            "take_words に渡せるのは文字列だけです",
        ),
        (
            "say drop_lines(1, 1);",
            "drop_lines に渡せるのは文字列だけです",
        ),
        (
            "say reverse_lines(1);",
            "reverse_lines に渡せるのは文字列だけです",
        ),
        (
            "say sort_chars(1);",
            "sort_chars に渡せるのは文字列だけです",
        ),
        (
            "say unique_words(1);",
            "unique_words に渡せるのは文字列だけです",
        ),
        (
            "say unique_chars(1);",
            "unique_chars に渡せるのは文字列だけです",
        ),
        (
            "say longest_line(1);",
            "longest_line に渡せるのは文字列だけです",
        ),
        (
            "say shortest_line(1);",
            "shortest_line に渡せるのは文字列だけです",
        ),
        (
            "say line_lengths(1);",
            "line_lengths に渡せるのは文字列だけです",
        ),
        (
            "say word_lengths(1);",
            "word_lengths に渡せるのは文字列だけです",
        ),
        (
            "say count_unique_words(1);",
            "count_unique_words に渡せるのは文字列だけです",
        ),
        (
            'say take_words("egg");',
            "take_words の引数は 2 個ですが、1 個渡されています",
        ),
        (
            'say sort_chars("egg", "milk");',
            "sort_chars の引数は 1 個ですが、2 個渡されています",
        ),
    ],
)
def test_string_expansion10_errors(source, message):
    assert message in _error(source)


def test_string_expansion10_error_has_line_and_is_rescuable(capsys):
    out = _run(
        "try {\n"
        '  say take_lines("egg", -1);\n'
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == (
        "AURORA: line 2: take_lines の行数は "
        "0 以上で書いてください\n"
    )


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe take_words(text, count) { serve "自前"; }'
        ' recipe reverse_lines(text) { serve "自前"; }'
        ' recipe unique_chars(text) { serve "自前"; }'
        ' recipe count_unique_words(text) { serve "自前"; }'
        'say take_words("egg milk", 1);'
        'say reverse_lines("egg");'
        'say unique_chars("egg");'
        'say count_unique_words("egg milk");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 4


# 📌 CLI と対話モード
def test_cli_runs_proofreading_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "proofreading.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 単語数が範囲外です\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion10(capsys):
    lines = iter(
        [
            ":help",
            'take_words("egg milk sugar", 2)',
            'sort_chars("sugar")',
            'count_unique_words("egg milk egg")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "take_words" in out
    assert "count_unique_words" in out
    assert out.endswith("egg milk\nagrsu\n2\n")
