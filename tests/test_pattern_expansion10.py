"""Phase 141 正規表現の拡充 10 のテスト（#141）。

pattern_first_half_matches / pattern_second_half_matches /
pattern_even_index_matches / pattern_odd_index_matches /
pattern_matches_longer_than / pattern_matches_shorter_than
（前半・後半・偶数位置・奇数位置・長さより長い／短い一致の
抽出）、pattern_upper_each_match / pattern_lower_each_match
（一致ごとの大文字化・小文字化）、
pattern_sort_matches_by_length_desc（長さの降順の並び替え）、
pattern_match_length_range（長さの幅）、
pattern_longest_gap_length / pattern_shortest_gap_length /
pattern_average_gap_length（間の部分の長さの最大・最小・平均）
を確認する。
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


# 📌 前半・後半・偶数位置・奇数位置・長さより長い／短いの抽出
def test_extract_halves_indexes_and_lengths(capsys):
    out = _run(
        r'add memo = "a1 bb22 ccc333 dddd4444 eeeee55555";'
        r' say pattern_first_half_matches(memo, "[a-z]+[0-9]+");'
        r' say pattern_second_half_matches(memo, "[a-z]+[0-9]+");'
        r' say pattern_first_half_matches("a1 bb22", "[a-z]+[0-9]+");'
        r' say pattern_second_half_matches("卵", "[0-9]+");'
        r' say pattern_even_index_matches(memo, "[a-z]+[0-9]+");'
        r' say pattern_odd_index_matches(memo, "[a-z]+[0-9]+");'
        r' say pattern_odd_index_matches("卵", "[0-9]*");'
        r' say pattern_matches_longer_than(memo, "[a-z]+[0-9]+", 6);'
        r' say pattern_matches_shorter_than(memo, "[a-z]+[0-9]+", 6);'
        r' say pattern_matches_longer_than("卵", "[0-9]*", 0);'
        r' say pattern_first_half_matches("Aurora aurora", "aurora", "i");',
        capsys,
    )

    assert out == (
        'AURORA: ["a1", "bb22", "ccc333"]\n'
        'AURORA: ["dddd4444", "eeeee55555"]\n'
        'AURORA: ["a1"]\n'
        "AURORA: []\n"
        'AURORA: ["a1", "ccc333", "eeeee55555"]\n'
        'AURORA: ["bb22", "dddd4444"]\n'
        'AURORA: [""]\n'
        'AURORA: ["dddd4444", "eeeee55555"]\n'
        'AURORA: ["a1", "bb22"]\n'
        "AURORA: []\n"
        'AURORA: ["Aurora"]\n'
    )


# 📌 一致ごとの大文字化・小文字化と長さの降順の並び替え
def test_upper_lower_each_and_sort_desc(capsys):
    out = _run(
        r'say pattern_upper_each_match("Egg 12 Milk 3", "[a-z]+");'
        r' say pattern_lower_each_match("Egg 12 Milk 3", "[A-Z][a-z]+");'
        r' say pattern_upper_each_match("卵12個", "[0-9]+");'
        r' say pattern_lower_each_match("卵", "[0-9]+");'
        r' say pattern_sort_matches_by_length_desc('
        r'"ccc1 a22 bb333", "[a-z]+[0-9]+");'
        r' say pattern_sort_matches_by_length_desc('
        r'"bb1 aa2 c3", "[a-z]+[0-9]");'
        r' say pattern_sort_matches_by_length_desc("卵", "[0-9]+");',
        capsys,
    )

    assert out == (
        "AURORA: EGG 12 MILK 3\n"
        "AURORA: egg 12 milk 3\n"
        "AURORA: 卵12個\n"
        "AURORA: 卵\n"
        'AURORA: ["bb333", "ccc1", "a22"]\n'
        'AURORA: ["bb1", "aa2", "c3"]\n'
        "AURORA: []\n"
    )


# 📌 長さの幅と、間の部分の長さの最大・最小・平均
def test_length_range_and_gap_stats(capsys):
    out = _run(
        r'add memo = "a1 bb22 ccc333 dddd4444";'
        r' say pattern_match_length_range(memo, "[a-z]+[0-9]+");'
        r' say pattern_match_length_range("卵12個", "[0-9]+");'
        r' say pattern_match_length_range("卵", "[0-9]+");'
        r' say pattern_match_length_range("卵", "[0-9]*");'
        r' say pattern_longest_gap_length('
        r'"卵12個、345円です。6個", "[0-9]+");'
        r' say pattern_shortest_gap_length('
        r'"卵12個、345円です。6個", "[0-9]+");'
        r' say pattern_average_gap_length('
        r'"卵12個、345円です。6個", "[0-9]+");'
        r' say pattern_longest_gap_length("卵12個", "[0-9]+");'
        r' say pattern_shortest_gap_length("卵", "[0-9]+");'
        r' say pattern_average_gap_length("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == (
        "AURORA: 6\n"
        "AURORA: 0\n"
        "AURORA: -1\n"
        "AURORA: 0\n"
        "AURORA: 4\n"
        "AURORA: 2\n"
        "AURORA: 3.0\n"
        "AURORA: -1\n"
        "AURORA: -1\n"
        "AURORA: 0.0\n"
    )


# 📌 形の違う指定は行番号付き日本語エラー
def test_pattern_expansion10_errors():
    assert "長さは0 以上の整数" in _error(
        r'say pattern_matches_longer_than("卵12個", "[0-9]+", -1);'
    )
    assert "長さは0 以上の整数" in _error(
        r'say pattern_matches_shorter_than("卵12個", "[0-9]+", 1.5);'
    )
    assert "文字列だけ" in _error(
        r'say pattern_first_half_matches(1, "[0-9]+");'
    )
    assert "パターンは文字列" in _error(
        r'say pattern_upper_each_match("卵", 1);'
    )
    assert "使えません" in _error(
        r'say pattern_average_gap_length("卵", "卵", "x");'
    )


def test_pattern_expansion10_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_matches_shorter_than("卵", "[0-9]+", -1); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_first_half_matches(text, pattern) '
        r'{ serve ["卵"]; }'
        r' say pattern_first_half_matches("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == 'AURORA: ["卵"]\n'


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'pattern_first_half_matches("a1 bb22", "[a-z]+[0-9]+")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "pattern_first_half_matches" in out
    assert "pattern_average_gap_length" in out


def test_cli_e2e_sieving(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/sieving.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "長さは 0 以上です" in result.stdout
