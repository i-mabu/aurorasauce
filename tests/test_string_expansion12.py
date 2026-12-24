"""Phase 137 文字列の拡充 12 のテスト（#137）。

first_half_chars / second_half_chars / even_index_chars /
odd_index_chars / even_index_words / odd_index_words /
remove_shortest_word / remove_longest_word /
sort_range_chars / rotate_range_chars /
words_between_lengths / count_words_between /
count_distinct_chars を、字句解析から評価・CLI・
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


# 📌 前半・後半の文字
def test_first_and_second_half_chars(capsys):
    out = _run(
        'say first_half_chars("sugar");'
        'say second_half_chars("sugar");'
        'say first_half_chars("eggs");'
        'say second_half_chars("eggs");'
        'say first_half_chars("a");'
        'say second_half_chars("a");'
        'say first_half_chars("");'
        'say second_half_chars("");',
        capsys,
    )

    assert out == (
        "AURORA: sug\n"
        "AURORA: ar\n"
        "AURORA: eg\n"
        "AURORA: gs\n"
        "AURORA: a\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 偶数・奇数位置の文字
def test_even_and_odd_index_chars(capsys):
    out = _run(
        'say even_index_chars("sugar");'
        'say odd_index_chars("sugar");'
        'say even_index_chars("a");'
        'say odd_index_chars("a");'
        'say even_index_chars("");'
        'say odd_index_chars("");',
        capsys,
    )

    assert out == (
        "AURORA: sgr\n"
        "AURORA: ua\n"
        "AURORA: a\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 偶数・奇数位置の単語
def test_even_and_odd_index_words(capsys):
    out = _run(
        'say even_index_words("egg milk sugar flour");'
        'say odd_index_words("egg milk sugar flour");'
        'say even_index_words("egg");'
        'say odd_index_words("egg");'
        'say even_index_words("");'
        'say odd_index_words("  ");',
        capsys,
    )

    assert out == (
        'AURORA: ["egg", "sugar"]\n'
        'AURORA: ["milk", "flour"]\n'
        'AURORA: ["egg"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


# 📌 最短・最長単語の取り除き
def test_remove_shortest_and_longest_word(capsys):
    out = _run(
        'say remove_shortest_word("egg milk sugar");'
        'say remove_longest_word("egg milk sugar");'
        'say remove_shortest_word("egg jam milk");'
        'say remove_longest_word("milk eggs jam");'
        'say remove_shortest_word("egg");'
        'say remove_longest_word("egg");',
        capsys,
    )

    assert out == (
        "AURORA: milk sugar\n"
        "AURORA: egg milk\n"
        "AURORA: jam milk\n"
        "AURORA: eggs jam\n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 範囲の並び替えと回転
def test_sort_and_rotate_range_chars(capsys):
    out = _run(
        'say sort_range_chars("sugar", 1, 4);'
        'say sort_range_chars("sugar", 0, 5);'
        'say sort_range_chars("sugar", 2, 2);'
        'say rotate_range_chars("sugar", 1, 4, 1);'
        'say rotate_range_chars("sugar", 1, 4, -1);'
        'say rotate_range_chars("sugar", 1, 4, 4);'
        'say rotate_range_chars("sugar", 2, 2, 3);',
        capsys,
    )

    assert out == (
        "AURORA: sagur\n"
        "AURORA: agrsu\n"
        "AURORA: sugar\n"
        "AURORA: sgaur\n"
        "AURORA: saugr\n"
        "AURORA: sgaur\n"
        "AURORA: sugar\n"
    )


# 📌 長さ範囲内の単語と件数
def test_words_between_lengths_and_count(capsys):
    out = _run(
        'say words_between_lengths('
        '"egg milk sugar flour", 4, 5);'
        'say count_words_between('
        '"egg milk sugar flour", 4, 5);'
        'say words_between_lengths("egg milk", 3, 3);'
        'say words_between_lengths("egg milk", 0, 2);'
        'say count_words_between("", 0, 5);',
        capsys,
    )

    assert out == (
        'AURORA: ["milk", "sugar", "flour"]\n'
        "AURORA: 3\n"
        'AURORA: ["egg"]\n'
        "AURORA: []\n"
        "AURORA: 0\n"
    )


# 📌 文字の種類数
def test_count_distinct_chars(capsys):
    out = _run(
        'say count_distinct_chars("egg");'
        'say count_distinct_chars("Eeg");'
        'say count_distinct_chars("");'
        'say count_distinct_chars("あいうあ");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 3\n"
    )


# 📌 元の文字列は変わらない
def test_original_text_is_unchanged(capsys):
    out = _run(
        'add text = "egg milk sugar";'
        "say remove_longest_word(text);"
        "say sort_range_chars(text, 0, 3);"
        "say text;",
        capsys,
    )

    assert out == (
        "AURORA: egg milk\n"
        "AURORA: egg milk sugar\n"
        "AURORA: egg milk sugar\n"
    )


# 📌 範囲外・形違いのエラー
def test_errors_have_line_numbers():
    assert "line 1" in _error('say first_half_chars(3);')
    assert "line 1" in _error('say even_index_words(3);')
    assert "取り除ける単語" not in _error(
        'say remove_shortest_word("");'
    )
    assert "単語がありません" in _error(
        'say remove_shortest_word("");'
    )
    assert "単語がありません" in _error(
        'say remove_longest_word("  ");'
    )
    assert "0 以上" in _error(
        'say sort_range_chars("egg", -1, 2);'
    )
    assert "終了位置以下" in _error(
        'say sort_range_chars("egg", 2, 1);'
    )
    assert "範囲外" in _error(
        'say rotate_range_chars("egg", 0, 4, 1);'
    )
    assert "整数" in _error(
        'say rotate_range_chars("egg", 0, 2, 0.5);'
    )
    assert "0 以上" in _error(
        'say words_between_lengths("egg", -1, 3);'
    )
    assert "上限以下" in _error(
        'say count_words_between("egg", 4, 3);'
    )
    assert "line 2" in _error(
        'say "egg";\nsay count_distinct_chars(3);'
    )


# 📌 try / rescue で受け止められる
def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say remove_longest_word("");'
        "} rescue problem {"
        '  say "取り除けません";'
        "}",
        capsys,
    )

    assert out == "AURORA: 取り除けません\n"


# 📌 引数の個数違い
def test_arity_errors():
    assert _error('say first_half_chars("egg", "milk");')
    assert _error('say sort_range_chars("egg", 0);')
    assert _error('say words_between_lengths("egg", 1);')


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe first_half_chars(text) { serve "自前"; }'
        ' recipe remove_longest_word(text) { serve "自前"; }'
        ' recipe count_distinct_chars(text) { serve "自前"; }'
        'say first_half_chars("egg");'
        'say remove_longest_word("egg milk");'
        'say count_distinct_chars("egg");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 3


# 📌 CLI と対話モード
def test_cli_runs_spelling_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "spelling.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert (
        "AURORA: 取り除ける単語はありません\n"
        in result.stdout
    )
    assert result.stderr == ""


def test_repl_can_use_string_expansion12(capsys):
    lines = iter(
        [
            ":help",
            'first_half_chars("sugar")',
            'count_distinct_chars("egg")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "first_half_chars" in out
    assert "count_distinct_chars" in out
    assert out.endswith("sug\n2\n")
