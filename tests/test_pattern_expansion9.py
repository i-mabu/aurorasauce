"""Phase 130 正規表現の拡充 9 のテスト（#130）。

pattern_center_matches / pattern_every_nth_match /
pattern_matches_length_between / pattern_nth_from_end_match
（中央・n 個おき・長さの範囲・後ろからの抽出）、
pattern_reverse_each_match / pattern_sort_matches_by_length
（一致ごとの反転と長さ順の並び替え）、
pattern_wrap_nth_match / pattern_mask_between
（n 番目の囲みと範囲のマスク）、
pattern_count_empty_matches / pattern_count_nonempty_matches
（空・空でない一致の件数）、
pattern_max_match_length / pattern_min_match_length
（長さの最大・最小）、pattern_total_gap_length
（間の部分の長さの合計）を確認する。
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


# 📌 中央・n 個おき・長さの範囲・後ろからの抽出
def test_extract_center_every_nth_between_from_end(capsys):
    out = _run(
        r'add memo = "a1 bb22 ccc333 dddd4444";'
        r' say pattern_center_matches(memo, "[a-z]+[0-9]+");'
        r' say pattern_center_matches("a1 bb22 ccc333", "[a-z]+[0-9]+");'
        r' say pattern_center_matches("卵", "[0-9]+");'
        r' say pattern_every_nth_match(memo, "[a-z]+[0-9]+", 2);'
        r' say pattern_every_nth_match(memo, "[a-z]+[0-9]+", 1);'
        r' say pattern_matches_length_between(memo, "[a-z]+[0-9]+", 4, 6);'
        r' say pattern_matches_length_between("卵", "[0-9]*", 0, 0);'
        r' say pattern_nth_from_end_match(memo, "[a-z]+[0-9]+", 1);'
        r' say pattern_nth_from_end_match(memo, "[a-z]+[0-9]+", 5);'
        r' say pattern_center_matches("Aurora aurora", "aurora", "i");',
        capsys,
    )

    assert out == (
        'AURORA: ["bb22", "ccc333"]\n'
        'AURORA: ["bb22"]\n'
        "AURORA: []\n"
        'AURORA: ["a1", "ccc333"]\n'
        'AURORA: ["a1", "bb22", "ccc333", "dddd4444"]\n'
        'AURORA: ["bb22", "ccc333"]\n'
        'AURORA: ["", ""]\n'
        "AURORA: dddd4444\n"
        "AURORA: \n"
        'AURORA: ["Aurora", "aurora"]\n'
    )


# 📌 一致ごとの反転と長さ順の並び替え
def test_reverse_each_and_sort_by_length(capsys):
    out = _run(
        r'say pattern_reverse_each_match("abc 123 de", "[a-z]+");'
        r' say pattern_reverse_each_match("卵12個", "[0-9]+");'
        r' say pattern_reverse_each_match("卵", "[0-9]+");'
        r' say pattern_sort_matches_by_length("ccc1 a22 bb333", "[a-z]+[0-9]+");'
        r' say pattern_sort_matches_by_length("bb1 aa2 c3", "[a-z]+[0-9]");'
        r' say pattern_sort_matches_by_length("卵", "[0-9]+");',
        capsys,
    )

    assert out == (
        "AURORA: cba 123 ed\n"
        "AURORA: 卵21個\n"
        "AURORA: 卵\n"
        'AURORA: ["a22", "ccc1", "bb333"]\n'
        'AURORA: ["c3", "bb1", "aa2"]\n'
        "AURORA: []\n"
    )


# 📌 n 番目の囲みと範囲のマスク
def test_wrap_nth_and_mask_between(capsys):
    out = _run(
        r'add memo = "a1 bb22 ccc333 dddd4444";'
        r' say pattern_wrap_nth_match(memo, "[0-9]+", 2, "[", "]");'
        r' say pattern_wrap_nth_match(memo, "[0-9]+", 9, "[", "]");'
        r' say pattern_wrap_nth_match("卵", "[0-9]*", 1, "[", "]");'
        r' say pattern_mask_between(memo, "[0-9]+", 2, 3);'
        r' say pattern_mask_between(memo, "[0-9]+", 3, 9, "#");'
        r' say pattern_mask_between("卵", "[0-9]+", 1, 2);'
        r' say pattern_mask_between("A1 a2", "[a-z][0-9]", 1, 1, "*", "i");',
        capsys,
    )

    assert out == (
        "AURORA: a1 bb[22] ccc333 dddd4444\n"
        "AURORA: a1 bb22 ccc333 dddd4444\n"
        "AURORA: []卵\n"
        "AURORA: a1 bb** ccc*** dddd4444\n"
        "AURORA: a1 bb22 ccc### dddd####\n"
        "AURORA: 卵\n"
        "AURORA: ** a2\n"
    )


# 📌 空・空でない一致の件数、長さの最大・最小、間の部分の合計
def test_counts_max_min_total_gap(capsys):
    out = _run(
        r'add memo = "a1 bb22 ccc333 dddd4444";'
        r' say pattern_count_empty_matches("卵", "[0-9]*");'
        r' say pattern_count_nonempty_matches("卵", "[0-9]*");'
        r' say pattern_count_empty_matches(memo, "[0-9]+");'
        r' say pattern_count_nonempty_matches(memo, "[0-9]+");'
        r' say pattern_max_match_length(memo, "[a-z]+[0-9]+");'
        r' say pattern_min_match_length(memo, "[a-z]+[0-9]+");'
        r' say pattern_max_match_length("卵", "[0-9]+");'
        r' say pattern_min_match_length("卵", "[0-9]*");'
        r' say pattern_total_gap_length(memo, "[a-z]+[0-9]+");'
        r' say pattern_total_gap_length("卵12個34", "[0-9]+");'
        r' say pattern_total_gap_length("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 4\n"
        "AURORA: 8\n"
        "AURORA: 2\n"
        "AURORA: -1\n"
        "AURORA: 0\n"
        "AURORA: 3\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
    )


# 📌 形の違う指定は行番号付き日本語エラー
def test_pattern_expansion9_errors():
    assert "間隔は1 以上の整数" in _error(
        r'say pattern_every_nth_match("卵12個", "[0-9]+", 0);'
    )
    assert "何番目かは1 以上の整数" in _error(
        r'say pattern_nth_from_end_match("卵12個", "[0-9]+", 1.5);'
    )
    assert "短い側の長さは0 以上の整数" in _error(
        r'say pattern_matches_length_between("卵12個", "[0-9]+", -1, 2);'
    )
    assert "長い側の長さは短い側の長さ以上" in _error(
        r'say pattern_matches_length_between("卵12個", "[0-9]+", 3, 2);'
    )
    assert "前に付ける文字列は文字列" in _error(
        r'say pattern_wrap_nth_match("卵12個", "[0-9]+", 1, 1, "]");'
    )
    assert "後ろに付ける文字列は文字列" in _error(
        r'say pattern_wrap_nth_match("卵12個", "[0-9]+", 1, "[", 1);'
    )
    assert "終了の何番目かは開始の何番目か以上" in _error(
        r'say pattern_mask_between("卵12個", "[0-9]+", 2, 1);'
    )
    assert "伏せる文字は 1 文字" in _error(
        r'say pattern_mask_between("卵12個", "[0-9]+", 1, 1, "**");'
    )
    assert "文字列だけ" in _error(
        r'say pattern_center_matches(1, "[0-9]+");'
    )
    assert "パターンは文字列" in _error(
        r'say pattern_max_match_length("卵", 1);'
    )
    assert "使えません" in _error(
        r'say pattern_total_gap_length("卵", "卵", "x");'
    )


def test_pattern_expansion9_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_mask_between("卵", "[0-9]+", 0, 1); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_center_matches(text, pattern) '
        r'{ serve ["卵"]; }'
        r' say pattern_center_matches("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == 'AURORA: ["卵"]\n'


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'pattern_center_matches("a1 bb22 ccc333", "[a-z]+[0-9]+")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "pattern_center_matches" in out
    assert "pattern_total_gap_length" in out


def test_cli_e2e_gleaning(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/gleaning.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "間隔は 1 以上です" in result.stdout
