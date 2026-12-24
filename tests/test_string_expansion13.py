"""Phase 148 文字列の拡充 13 のテスト（#148）。

first_third_chars / middle_third_chars / last_third_chars /
drop_shortest_words / drop_longest_words /
keep_shortest_words / keep_longest_words /
adjacent_word_length_differences /
reverse_sort_range_chars / count_words_longer_than /
count_words_shorter_than / chars_between /
count_chars_between を、字句解析から評価・CLI・
対話モードまで通して確認する。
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


# 📌 3 等分した文字
def test_third_chars(capsys):
    out = _run(
        'say first_third_chars("sugarmilk");'
        'say middle_third_chars("sugarmilk");'
        'say last_third_chars("sugarmilk");'
        'say first_third_chars("sugar");'
        'say middle_third_chars("sugar");'
        'say last_third_chars("sugar");'
        'say first_third_chars("ab");'
        'say middle_third_chars("ab");'
        'say last_third_chars("ab");'
        'say first_third_chars("");'
        'say middle_third_chars("");'
        'say last_third_chars("");',
        capsys,
    )

    assert out == (
        "AURORA: sug\n"
        "AURORA: arm\n"
        "AURORA: ilk\n"
        "AURORA: su\n"
        "AURORA: ga\n"
        "AURORA: r\n"
        "AURORA: a\n"
        "AURORA: b\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 短い・長い単語の取り除きと保持
def test_drop_and_keep_words(capsys):
    out = _run(
        'say drop_shortest_words("egg milk sugar jam flour", 2);'
        'say drop_longest_words("egg milk sugar jam flour", 2);'
        'say keep_shortest_words("egg milk sugar jam flour", 3);'
        'say keep_longest_words("egg milk sugar jam flour", 3);'
        'say drop_shortest_words("egg milk", 0);'
        'say keep_longest_words("egg milk", 0);'
        'say drop_longest_words("egg milk", 2);'
        'say keep_shortest_words("", 0);',
        capsys,
    )

    assert out == (
        "AURORA: milk sugar flour\n"
        "AURORA: egg milk jam\n"
        "AURORA: egg jam milk\n"
        "AURORA: sugar flour milk\n"
        "AURORA: egg milk\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 隣り合う単語の長さの絶対差
def test_adjacent_word_length_differences(capsys):
    out = _run(
        'say adjacent_word_length_differences('
        '"egg sugar milk milk");'
        'say adjacent_word_length_differences("egg");'
        'say adjacent_word_length_differences("");',
        capsys,
    )

    assert out == (
        "AURORA: [2, 1, 0]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 範囲の降順並び替え
def test_reverse_sort_range_chars(capsys):
    out = _run(
        'say reverse_sort_range_chars("sugar", 0, 5);'
        'say reverse_sort_range_chars("sugar", 1, 4);'
        'say reverse_sort_range_chars("sugar", 2, 2);',
        capsys,
    )

    assert out == (
        "AURORA: usrga\n"
        "AURORA: sugar\n"
        "AURORA: sugar\n"
    )


# 📌 境界より長い・短い単語の件数
def test_count_words_longer_and_shorter(capsys):
    out = _run(
        'say count_words_longer_than("egg milk sugar flour", 4);'
        'say count_words_shorter_than("egg milk sugar flour", 5);'
        'say count_words_longer_than("egg milk", 0);'
        'say count_words_shorter_than("", 5);',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
    )


# 📌 文字コード範囲内の文字と件数
def test_chars_between_and_count(capsys):
    out = _run(
        'say chars_between("sugar", "a", "r");'
        'say count_chars_between("sugar", "a", "r");'
        'say chars_between("Sugar", "a", "z");'
        'say chars_between("egg", "e", "e");'
        'say count_chars_between("", "a", "z");',
        capsys,
    )

    assert out == (
        "AURORA: gar\n"
        "AURORA: 3\n"
        "AURORA: ugar\n"
        "AURORA: e\n"
        "AURORA: 0\n"
    )


# 📌 元の文字列は変わらない
def test_original_text_is_unchanged(capsys):
    out = _run(
        'add text = "egg milk sugar";'
        "say drop_longest_words(text, 1);"
        "say reverse_sort_range_chars(text, 0, 3);"
        "say text;",
        capsys,
    )

    assert out == (
        "AURORA: egg milk\n"
        "AURORA: gge milk sugar\n"
        "AURORA: egg milk sugar\n"
    )


# 📌 範囲外・形違いのエラー
def test_errors_have_line_numbers():
    assert "line 1" in _error('say first_third_chars(3);')
    assert "個数" in _error(
        'say drop_shortest_words("egg milk", 3);'
    )
    assert "個数" in _error(
        'say keep_longest_words("egg milk", -1);'
    )
    assert "整数" in _error(
        'say keep_shortest_words("egg milk", 0.5);'
    )
    assert "0 以上" in _error(
        'say reverse_sort_range_chars("egg", -1, 2);'
    )
    assert "終了位置以下" in _error(
        'say reverse_sort_range_chars("egg", 2, 1);'
    )
    assert "範囲外" in _error(
        'say reverse_sort_range_chars("egg", 0, 4);'
    )
    assert "0 以上" in _error(
        'say count_words_longer_than("egg", -1);'
    )
    assert "1 文字" in _error(
        'say chars_between("egg", "ab", "z");'
    )
    assert "上限以下" in _error(
        'say count_chars_between("egg", "z", "a");'
    )
    assert "line 2" in _error(
        'say "egg";\nsay chars_between("egg", 1, "z");'
    )


# 📌 try / rescue で受け止められる
def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say drop_shortest_words("egg milk", 3);'
        "} rescue problem {"
        '  say "取り除けません";'
        "}",
        capsys,
    )

    assert out == "AURORA: 取り除けません\n"


# 📌 引数の個数違い
def test_wrong_argument_counts():
    assert _error('say first_third_chars("egg", "milk");')
    assert _error('say drop_shortest_words("egg");')
    assert _error('say chars_between("egg", "a");')


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe first_third_chars(text) { serve "自前"; }'
        ' recipe drop_longest_words(text, count) {'
        ' serve "自前"; }'
        ' recipe chars_between(text, low, high) {'
        ' serve "自前"; }'
        'say first_third_chars("egg");'
        'say drop_longest_words("egg milk", 1);'
        'say chars_between("egg", "a", "z");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 3


# 📌 CLI と対話モード
def test_cli_runs_typesetting_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "typesetting.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 個数が多すぎます\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion13(capsys):
    lines = iter(
        [
            ":help",
            'first_third_chars("sugarmilk")',
            'count_chars_between("sugar", "a", "r")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "first_third_chars" in out
    assert "count_chars_between" in out
    assert out.endswith("sug\n3\n")
