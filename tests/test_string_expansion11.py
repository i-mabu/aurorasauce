"""Phase 126 文字列の拡充 11 のテスト（#126）。

center_chars / center_words / every_nth_word /
every_nth_char / words_at_least_length /
words_at_most_length / reverse_range_chars /
reverse_each_word / sort_words_by_length / wrap_words /
count_vowels / count_consonants / is_all_same_char を、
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


# 📌 中央の文字と単語
def test_center_chars_and_words(capsys):
    out = _run(
        'say center_chars("sugar");'
        'say center_chars("eggs");'
        'say center_chars("a");'
        'say center_words("egg milk sugar");'
        'say center_words("egg milk sugar flour");'
        'say center_words("egg");',
        capsys,
    )

    assert out == (
        "AURORA: g\n"
        "AURORA: gg\n"
        "AURORA: a\n"
        'AURORA: ["milk"]\n'
        'AURORA: ["milk", "sugar"]\n'
        'AURORA: ["egg"]\n'
    )


# 📌 間隔ごとの単語と文字
def test_every_nth_word_and_char(capsys):
    out = _run(
        'say every_nth_word("egg milk sugar flour", 2);'
        'say every_nth_word("egg milk", 1);'
        'say every_nth_word("egg milk", 5);'
        'say every_nth_word("", 2);'
        'say every_nth_char("sugar", 2);'
        'say every_nth_char("sugar", 1);'
        'say every_nth_char("", 2);',
        capsys,
    )

    assert out == (
        "AURORA: egg sugar\n"
        "AURORA: egg milk\n"
        "AURORA: egg\n"
        "AURORA: \n"
        "AURORA: sgr\n"
        "AURORA: sugar\n"
        "AURORA: \n"
    )


# 📌 長さでの単語の絞り込み
def test_words_by_length(capsys):
    out = _run(
        'say words_at_least_length("egg milk sugar flour", 5);'
        'say words_at_least_length("egg milk", 4);'
        'say words_at_least_length("egg milk", 0);'
        'say words_at_most_length("egg milk sugar flour", 4);'
        'say words_at_most_length("egg milk", 3);'
        'say words_at_most_length("", 3);',
        capsys,
    )

    assert out == (
        'AURORA: ["sugar", "flour"]\n'
        'AURORA: ["milk"]\n'
        'AURORA: ["egg", "milk"]\n'
        'AURORA: ["egg", "milk"]\n'
        'AURORA: ["egg"]\n'
        "AURORA: []\n"
    )


# 📌 範囲の逆順・単語ごとの逆順・長さ順・囲み
def test_reverse_sort_and_wrap(capsys):
    out = _run(
        'say reverse_range_chars("sugar", 1, 4);'
        'say reverse_range_chars("sugar", 0, 5);'
        'say reverse_range_chars("sugar", 2, 2);'
        'say reverse_each_word("egg milk");'
        'say reverse_each_word("");'
        'say sort_words_by_length("sugar egg milk");'
        'say sort_words_by_length("milk egg rice");'
        'say sort_words_by_length("");'
        'say wrap_words("egg milk", "【", "】");'
        'say wrap_words("egg", "", "!");'
        'say wrap_words("", "【", "】");',
        capsys,
    )

    assert out == (
        "AURORA: sagur\n"
        "AURORA: ragus\n"
        "AURORA: sugar\n"
        "AURORA: gge klim\n"
        "AURORA: \n"
        'AURORA: ["egg", "milk", "sugar"]\n'
        'AURORA: ["egg", "milk", "rice"]\n'
        "AURORA: []\n"
        "AURORA: 【egg】 【milk】\n"
        "AURORA: egg!\n"
        "AURORA: \n"
    )


# 📌 母音・子音の件数と同じ文字だけかの判定
def test_vowels_consonants_and_same_char(capsys):
    out = _run(
        'say count_vowels("Aurora sauce");'
        'say count_consonants("Aurora sauce");'
        'say count_vowels("AEIOU");'
        'say count_consonants("xyz");'
        'say count_vowels("卵 123");'
        'say count_consonants("卵 123");'
        'say count_vowels("");'
        'say is_all_same_char("aaa");'
        'say is_all_same_char("a");'
        'say is_all_same_char("egg");'
        'say is_all_same_char("");',
        capsys,
    )

    assert out == (
        "AURORA: 7\n"
        "AURORA: 4\n"
        "AURORA: 5\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 範囲外・形の違う入力・引数の個数違い
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say center_chars("");',
            "空の文字列のcenter_charsは取り出せません",
        ),
        (
            'say center_words("  ");',
            "単語の無い文字列のcenter_wordsは取り出せません",
        ),
        (
            'say every_nth_word("egg milk", 0);',
            "every_nth_word の間隔は 1 以上で書いてください",
        ),
        (
            'say every_nth_char("egg", -1);',
            "every_nth_char の間隔は 1 以上で書いてください",
        ),
        (
            'say every_nth_char("egg", 1.5);',
            "every_nth_char の間隔は整数で書いてください",
        ),
        (
            'say words_at_least_length("egg", -1);',
            "words_at_least_length の長さは "
            "0 以上で書いてください",
        ),
        (
            'say words_at_most_length("egg", "3");',
            "words_at_most_length の長さは数値で書いてください",
        ),
        (
            'say reverse_range_chars("egg", -1, 2);',
            "reverse_range_chars の開始位置は "
            "0 以上で書いてください",
        ),
        (
            'say reverse_range_chars("egg", 2, 1);',
            "reverse_range_chars の開始位置は"
            "終了位置以下で書いてください",
        ),
        (
            'say reverse_range_chars("egg", 0, 4);',
            "reverse_range_chars の終了位置 4 は範囲外です"
            "（文字は 3 個です）",
        ),
        (
            'say wrap_words("egg", 1, "】");',
            "wrap_words に渡せるのは文字列だけです",
        ),
        (
            "say center_chars(123);",
            "center_chars に渡せるのは文字列だけです",
        ),
        (
            'say count_vowels("egg", "milk");',
            "count_vowels の引数は 1 個ですが、"
            "2 個渡されています",
        ),
    ],
)
def test_string_expansion11_errors(source, message):
    assert message in _error(source)


def test_string_expansion11_error_has_line_and_is_rescuable(capsys):
    out = _run(
        "try {\n"
        '  say every_nth_word("egg milk", 0);\n'
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == (
        "AURORA: line 2: every_nth_word の間隔は "
        "1 以上で書いてください\n"
    )


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe center_chars(text) { serve "自前"; }'
        ' recipe wrap_words(text, left, right) { serve "自前"; }'
        ' recipe count_vowels(text) { serve "自前"; }'
        ' recipe is_all_same_char(text) { serve "自前"; }'
        'say center_chars("egg");'
        'say wrap_words("egg", "【", "】");'
        'say count_vowels("egg");'
        'say is_all_same_char("egg");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 4


# 📌 CLI と対話モード
def test_cli_runs_captioning_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "captioning.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 中央の文字はありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion11(capsys):
    lines = iter(
        [
            ":help",
            'center_chars("sugar")',
            'count_vowels("Aurora")',
            'is_all_same_char("aaa")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "center_chars" in out
    assert "is_all_same_char" in out
    assert out.endswith("g\n4\ntrue\n")
