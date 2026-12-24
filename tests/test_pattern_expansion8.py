"""Phase 119 正規表現の拡充 8 のテスト（#119）。

pattern_has_empty_match / pattern_has_nonempty_match
（空の部分への一致と空でない一致の判定）、
pattern_matches_not_containing /
pattern_matches_not_starting_with /
pattern_matches_not_ending_with（合わない一致の抽出）、
pattern_count_unique_matches（種類数）、
pattern_median_match_length（長さの中央値）、
pattern_first_match_length / pattern_last_match_length
（最初・最後の長さ）、
pattern_line_numbers_without_matching（一致しない行番号）、
pattern_mask_nth（n 番目の一致のマスク）、
pattern_wrap_first_match / pattern_wrap_last_match
（最初・最後の一致の囲み）を確認する。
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


# 📌 空の部分への一致と空でない一致の判定
def test_has_empty_and_nonempty_match(capsys):
    out = _run(
        r'say pattern_has_empty_match("卵", "[0-9]*");'
        r' say pattern_has_nonempty_match("卵", "[0-9]*");'
        r' say pattern_has_empty_match("卵12個", "[0-9]+");'
        r' say pattern_has_nonempty_match("卵12個", "[0-9]+");'
        r' say pattern_has_empty_match("卵", "[0-9]+");'
        r' say pattern_has_nonempty_match("Aurora", "aurora", "i");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: true\nAURORA: false\nAURORA: true\n"
    )


# 📌 部分・接頭辞・接尾辞に合わない一致の抽出
def test_matches_not_by_text(capsys):
    out = _run(
        r'add memo = "ab12 cd34 ef12";'
        r' say pattern_matches_not_containing(memo, "[a-z]+[0-9]+", "12");'
        r' say pattern_matches_not_containing(memo, "[a-z]+[0-9]+", "");'
        r' say pattern_matches_not_starting_with(memo, "[a-z]+[0-9]+", "ab");'
        r' say pattern_matches_not_ending_with(memo, "[a-z]+[0-9]+", "34");'
        r' say pattern_matches_not_containing("卵", "[0-9]+", "1");',
        capsys,
    )

    assert out == (
        'AURORA: ["cd34"]\nAURORA: []\n'
        'AURORA: ["cd34", "ef12"]\n'
        'AURORA: ["ab12", "ef12"]\nAURORA: []\n'
    )


# 📌 種類数と長さの中央値・最初と最後の長さ
def test_count_median_and_edge_lengths(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵12個、砂糖100g";'
        r' say pattern_count_unique_matches(memo, "[0-9]+");'
        r' say pattern_count_unique_matches("卵", "[0-9]+");'
        r' say pattern_median_match_length(memo, "[0-9]+");'
        r' say pattern_median_match_length("1 22 333", "[0-9]+");'
        r' say pattern_median_match_length("卵", "[0-9]+");'
        r' say pattern_first_match_length(memo, "[0-9]+");'
        r' say pattern_last_match_length(memo, "[0-9]+");'
        r' say pattern_first_match_length("卵", "[0-9]+");'
        r' say pattern_last_match_length("卵", "[0-9]*");',
        capsys,
    )

    assert out == (
        "AURORA: 3\nAURORA: 0\nAURORA: 2.0\nAURORA: 2.0\n"
        "AURORA: 0.0\nAURORA: 2\nAURORA: 3\n"
        "AURORA: -1\nAURORA: 0\n"
    )


# 📌 一致しない行番号
def test_line_numbers_without_matching(capsys):
    out = _run(
        r'add lines = join_lines(["卵", "牛乳", "卵焼き"]);'
        r' say pattern_line_numbers_without_matching(lines, "卵");'
        r' say pattern_line_numbers_without_matching(lines, "砂糖");'
        r' say pattern_line_numbers_without_matching("", "卵");',
        capsys,
    )

    assert out == "AURORA: [2]\nAURORA: [1, 2, 3]\nAURORA: []\n"


# 📌 n 番目の一致のマスク
def test_mask_nth(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、砂糖100g";'
        r' say pattern_mask_nth(memo, "[0-9]+", 1);'
        r' say pattern_mask_nth(memo, "[0-9]+", 2, "#");'
        r' say pattern_mask_nth(memo, "[0-9]+", 9);'
        r' say pattern_mask_nth("Aurora aurora", "aurora", 2, "#", "i");',
        capsys,
    )

    assert out == (
        "AURORA: 卵**個、牛乳3本、砂糖100g\n"
        "AURORA: 卵12個、牛乳#本、砂糖100g\n"
        "AURORA: 卵12個、牛乳3本、砂糖100g\n"
        "AURORA: Aurora ######\n"
    )


# 📌 最初・最後の一致の囲み
def test_wrap_first_and_last_match(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本";'
        r' say pattern_wrap_first_match(memo, "[0-9]+", "[", "]");'
        r' say pattern_wrap_last_match(memo, "[0-9]+", "[", "]");'
        r' say pattern_wrap_first_match("卵", "[0-9]+", "[", "]");'
        r' say pattern_wrap_last_match("卵", "[0-9]*", "[", "]");',
        capsys,
    )

    assert out == (
        "AURORA: 卵[12]個、牛乳3本\n"
        "AURORA: 卵12個、牛乳[3]本\n"
        "AURORA: 卵\nAURORA: 卵[]\n"
    )


# 📌 形の違う入力は行番号付きの日本語エラー
def test_pattern_expansion8_errors():
    assert "文字列だけ" in _error(
        r'say pattern_has_empty_match(1, "[0-9]+");'
    )
    assert "部分は文字列" in _error(
        r'say pattern_matches_not_containing("卵12個", "[0-9]+", 1);'
    )
    assert "接頭辞は文字列" in _error(
        r'say pattern_matches_not_starting_with("卵12個", "[0-9]+", 1);'
    )
    assert "接尾辞は文字列" in _error(
        r'say pattern_matches_not_ending_with("卵12個", "[0-9]+", 1);'
    )
    assert "何番目かは1 以上の整数" in _error(
        r'say pattern_mask_nth("卵12個", "[0-9]+", 0);'
    )
    assert "伏せる文字は 1 文字" in _error(
        r'say pattern_mask_nth("卵12個", "[0-9]+", 1, "##");'
    )
    assert "前に付ける文字列は文字列" in _error(
        r'say pattern_wrap_first_match("卵12個", "[0-9]+", 1, "]");'
    )
    assert "後ろに付ける文字列は文字列" in _error(
        r'say pattern_wrap_last_match("卵12個", "[0-9]+", "[", 1);'
    )
    assert "パターンは文字列" in _error(
        r'say pattern_median_match_length("卵", 1);'
    )
    assert "使えません" in _error(
        r'say pattern_count_unique_matches("卵", "卵", "x");'
    )


def test_pattern_expansion8_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_mask_nth("卵", "[0-9]+", 0); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_count_unique_matches(text, pattern) '
        r'{ serve 99; }'
        r' say pattern_count_unique_matches("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'pattern_count_unique_matches("卵12個、卵12個", "[0-9]+")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "pattern_has_empty_match" in out
    assert "pattern_wrap_last_match" in out


def test_cli_e2e_screening(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/screening.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "何番目かは 1 以上です" in result.stdout
