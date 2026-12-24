"""Phase 152 正規表現の拡充 11 のテスト（#152）。

pattern_first_third_matches / pattern_middle_third_matches /
pattern_last_third_matches（一致の 3 等分）、
pattern_drop_shortest_matches / pattern_drop_longest_matches /
pattern_keep_shortest_matches / pattern_keep_longest_matches
（短い・長い一致の取り除きと保持）、
pattern_adjacent_match_length_differences
（隣り合う一致の長さの差）、
pattern_reverse_sort_range_matches（範囲の中だけの降順）、
pattern_count_matches_longer_than /
pattern_count_matches_shorter_than
（境界より長い・短い一致の件数）、
pattern_gap_length_range / pattern_median_gap_length
（間の部分の長さの幅と中央値）を確認する。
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


# 📌 一致の 3 等分
def test_third_matches(capsys):
    out = _run(
        r'add memo = "a1 bb22 ccc333 dddd4444 eeeee55555";'
        r' say pattern_first_third_matches(memo, "[a-z]+[0-9]+");'
        r' say pattern_middle_third_matches(memo, "[a-z]+[0-9]+");'
        r' say pattern_last_third_matches(memo, "[a-z]+[0-9]+");'
        r' say pattern_first_third_matches("a1 bb22", "[a-z]+[0-9]+");'
        r' say pattern_middle_third_matches("a1 bb22", "[a-z]+[0-9]+");'
        r' say pattern_last_third_matches("a1 bb22", "[a-z]+[0-9]+");'
        r' say pattern_first_third_matches("卵12個", "[0-9]+");'
        r' say pattern_middle_third_matches("卵12個", "[0-9]+");'
        r' say pattern_last_third_matches("卵", "[0-9]+");'
        r' say pattern_first_third_matches("卵", "[0-9]*");'
        r' say pattern_middle_third_matches('
        r'"Aurora aurora AURORA", "aurora", "i");',
        capsys,
    )

    assert out == (
        'AURORA: ["a1", "bb22"]\n'
        'AURORA: ["ccc333", "dddd4444"]\n'
        'AURORA: ["eeeee55555"]\n'
        'AURORA: ["a1"]\n'
        'AURORA: ["bb22"]\n'
        "AURORA: []\n"
        'AURORA: ["12"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: [""]\n'
        'AURORA: ["aurora"]\n'
    )


# 📌 短い・長い一致の取り除きと保持
def test_drop_and_keep_matches(capsys):
    out = _run(
        r'add memo = "a1 bb22 ccc333 dddd4444 eeeee55555";'
        r' say pattern_drop_shortest_matches(memo, "[a-z]+[0-9]+", 2);'
        r' say pattern_drop_longest_matches(memo, "[a-z]+[0-9]+", 2);'
        r' say pattern_keep_shortest_matches(memo, "[a-z]+[0-9]+", 2);'
        r' say pattern_keep_longest_matches(memo, "[a-z]+[0-9]+", 2);'
        r' say pattern_drop_shortest_matches(memo, "[a-z]+[0-9]+", 0);'
        r' say pattern_keep_longest_matches(memo, "[a-z]+[0-9]+", 0);'
        r' say pattern_drop_longest_matches(memo, "[a-z]+[0-9]+", 5);'
        r' say pattern_drop_shortest_matches('
        r'"bb1 aa2 c3", "[a-z]+[0-9]", 1);'
        r' say pattern_drop_longest_matches('
        r'"bb1 aa2 c3", "[a-z]+[0-9]", 1);'
        r' say pattern_keep_longest_matches('
        r'"bb1 aa2 c3", "[a-z]+[0-9]", 2);'
        r' say pattern_keep_shortest_matches('
        r'"bb1 aa2 c3", "[a-z]+[0-9]", 2);'
        r' say pattern_keep_shortest_matches("卵", "[0-9]+", 0);',
        capsys,
    )

    assert out == (
        'AURORA: ["ccc333", "dddd4444", "eeeee55555"]\n'
        'AURORA: ["a1", "bb22", "ccc333"]\n'
        'AURORA: ["a1", "bb22"]\n'
        'AURORA: ["eeeee55555", "dddd4444"]\n'
        'AURORA: ["a1", "bb22", "ccc333", "dddd4444", '
        '"eeeee55555"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["bb1", "aa2"]\n'
        'AURORA: ["aa2", "c3"]\n'
        'AURORA: ["bb1", "aa2"]\n'
        'AURORA: ["c3", "bb1"]\n'
        "AURORA: []\n"
    )


# 📌 隣り合う一致の長さの差と、範囲の中だけの降順
def test_adjacent_differences_and_reverse_sort_range(capsys):
    out = _run(
        r'add memo = "a1 bb22 ccc333 dddd4444 eeeee55555";'
        r' say pattern_adjacent_match_length_differences('
        r'memo, "[a-z]+[0-9]+");'
        r' say pattern_adjacent_match_length_differences('
        r'"卵12個", "[0-9]+");'
        r' say pattern_adjacent_match_length_differences('
        r'"卵", "[0-9]+");'
        r' say pattern_reverse_sort_range_matches('
        r'memo, "[a-z]+[0-9]+", 1, 4);'
        r' say pattern_reverse_sort_range_matches('
        r'memo, "[a-z]+[0-9]+", 2, 2);'
        r' say pattern_reverse_sort_range_matches('
        r'memo, "[a-z]+[0-9]+", 0, 5);'
        r' say pattern_reverse_sort_range_matches('
        r'"卵", "[0-9]+", 0, 0);',
        capsys,
    )

    assert out == (
        "AURORA: [2, 2, 2, 2]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["a1", "dddd4444", "ccc333", "bb22", '
        '"eeeee55555"]\n'
        'AURORA: ["a1", "bb22", "ccc333", "dddd4444", '
        '"eeeee55555"]\n'
        'AURORA: ["eeeee55555", "dddd4444", "ccc333", '
        '"bb22", "a1"]\n'
        "AURORA: []\n"
    )


# 📌 境界より長い・短い一致の件数と、間の部分の幅・中央値
def test_count_longer_shorter_and_gap_stats(capsys):
    out = _run(
        r'add memo = "a1 bb22 ccc333 dddd4444 eeeee55555";'
        r' say pattern_count_matches_longer_than('
        r'memo, "[a-z]+[0-9]+", 6);'
        r' say pattern_count_matches_shorter_than('
        r'memo, "[a-z]+[0-9]+", 6);'
        r' say pattern_count_matches_longer_than("卵", "[0-9]*", 0);'
        r' say pattern_count_matches_shorter_than("卵", "[0-9]*", 1);'
        r' say pattern_gap_length_range('
        r'"卵12個、345円です。6個、78円", "[0-9]+");'
        r' say pattern_median_gap_length('
        r'"卵12個、345円です。6個、78円", "[0-9]+");'
        r' say pattern_median_gap_length("1a22cccc333", "[0-9]+");'
        r' say pattern_gap_length_range("1a22cccc333", "[0-9]+");'
        r' say pattern_gap_length_range("卵12個", "[0-9]+");'
        r' say pattern_median_gap_length("卵", "[0-9]+");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2.0\n"
        "AURORA: 2.5\n"
        "AURORA: 3\n"
        "AURORA: -1\n"
        "AURORA: 0.0\n"
    )


# 📌 形の違う指定は行番号付き日本語エラー
def test_pattern_expansion11_errors():
    assert "個数は0 以上の整数" in _error(
        r'say pattern_drop_shortest_matches("卵12個", "[0-9]+", -1);'
    )
    assert "個数は0 以上の整数" in _error(
        r'say pattern_keep_longest_matches("卵12個", "[0-9]+", 1.5);'
    )
    assert "個数は 0 から一致の個数（1 個）まで" in _error(
        r'say pattern_keep_shortest_matches("卵12個", "[0-9]+", 2);'
    )
    assert "境界は0 以上の整数" in _error(
        r'say pattern_count_matches_longer_than("卵12個", "[0-9]+", -1);'
    )
    assert "開始位置は0 以上の整数" in _error(
        r'say pattern_reverse_sort_range_matches("卵12個", "[0-9]+", -1, 1);'
    )
    assert "開始位置は終了位置以下" in _error(
        r'say pattern_reverse_sort_range_matches("卵12個", "[0-9]+", 1, 0);'
    )
    assert "終了位置 2 は範囲外です（一致は 1 件です）" in _error(
        r'say pattern_reverse_sort_range_matches("卵12個", "[0-9]+", 0, 2);'
    )
    assert "文字列だけ" in _error(
        r'say pattern_first_third_matches(1, "[0-9]+");'
    )
    assert "パターンは文字列" in _error(
        r'say pattern_gap_length_range("卵", 1);'
    )
    assert "使えません" in _error(
        r'say pattern_median_gap_length("卵", "卵", "x");'
    )
    assert "重すぎるため使えません" in _error(
        r'say pattern_first_third_matches("aaa", "(a+)+");'
    )


def test_pattern_expansion11_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_drop_longest_matches("卵", "[0-9]+", 1); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_first_third_matches(text, pattern) '
        r'{ serve ["卵"]; }'
        r' say pattern_first_third_matches("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == 'AURORA: ["卵"]\n'


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'pattern_first_third_matches("a1 bb22 c3", "[a-z]+[0-9]")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "pattern_first_third_matches" in out
    assert "pattern_median_gap_length" in out


def test_cli_e2e_winnowing(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/winnowing.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "個数は一致の個数までです" in result.stdout
