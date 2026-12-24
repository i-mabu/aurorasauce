"""Phase 86 正規表現の拡充 5 のテスト（#86）。

pattern_take_matches / pattern_drop_matches /
pattern_matches_between / pattern_remove_between /
pattern_replace_between（抽出と置換）、
pattern_match_frequencies / pattern_most_common_match /
pattern_least_common_match（集計）、
pattern_count_lines_matching /
pattern_count_lines_without_matching /
pattern_first_line_matching / pattern_last_line_matching（行）、
pattern_group_spans_all（グループ）を確認する。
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


# 📌 件数を限った抽出と範囲の抽出
def test_take_and_drop_matches(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個、砂糖100g";'
        r' say pattern_take_matches(memo, "[0-9]+", 2);'
        r' say pattern_take_matches(memo, "[0-9]+", 0);'
        r' say pattern_take_matches(memo, "[0-9]+", 9);'
        r' say pattern_drop_matches(memo, "[0-9]+", 2);'
        r' say pattern_drop_matches(memo, "[0-9]+", 0);'
        r' say pattern_drop_matches(memo, "[0-9]+", 9);'
        r' say pattern_take_matches("Aurora aurora", "aurora", 1, "i");',
        capsys,
    )

    assert out == (
        'AURORA: ["12", "3"]\nAURORA: []\n'
        'AURORA: ["12", "3", "2", "100"]\n'
        'AURORA: ["2", "100"]\n'
        'AURORA: ["12", "3", "2", "100"]\nAURORA: []\n'
        'AURORA: ["Aurora"]\n'
    )


def test_matches_between(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個、砂糖100g";'
        r' say pattern_matches_between(memo, "[0-9]+", 2, 3);'
        r' say pattern_matches_between(memo, "[0-9]+", 1, 1);'
        r' say pattern_matches_between(memo, "[0-9]+", 3, 9);'
        r' say pattern_matches_between(memo, "[0-9]+", 9, 10);'
        r' say pattern_matches_between("卵", "[0-9]+", 1, 2);',
        capsys,
    )

    assert out == (
        'AURORA: ["3", "2"]\nAURORA: ["12"]\n'
        'AURORA: ["2", "100"]\nAURORA: []\nAURORA: []\n'
    )


# 📌 範囲の取り除きと置換
def test_remove_and_replace_between(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個、砂糖100g";'
        r' say pattern_remove_between(memo, "[0-9]+", 2, 3);'
        r' say pattern_remove_between(memo, "[0-9]+", 9, 10);'
        r' say pattern_replace_between(memo, "[0-9]+", "X", 2, 3);'
        r' say pattern_replace_between(memo, "([0-9]+)", "[$1]", 1, 2);'
        r' say pattern_replace_between("Aurora aurora AURORA",'
        r' "aurora", "X", 2, 3, "i");',
        capsys,
    )

    assert out == (
        "AURORA: 卵12個、牛乳本、卵個、砂糖100g\n"
        "AURORA: 卵12個、牛乳3本、卵2個、砂糖100g\n"
        "AURORA: 卵12個、牛乳X本、卵X個、砂糖100g\n"
        "AURORA: 卵[12]個、牛乳[3]本、卵2個、砂糖100g\n"
        "AURORA: Aurora X X\n"
    )


# 📌 出現回数の集計
def test_match_frequencies(capsys):
    out = _run(
        r'say pattern_match_frequencies('
        r'"卵、牛乳、卵、砂糖、牛乳、卵", "卵|牛乳|砂糖");'
        r' say pattern_match_frequencies("卵", "[0-9]+");'
        r' say pattern_most_common_match("卵、牛乳、卵", "卵|牛乳");'
        r' say pattern_least_common_match("卵、牛乳、卵", "卵|牛乳");'
        r' say pattern_most_common_match("牛乳、卵", "卵|牛乳");'
        r' say pattern_least_common_match("牛乳、卵", "卵|牛乳");'
        r' say pattern_most_common_match("卵", "[0-9]+");'
        r' say pattern_least_common_match("卵", "[0-9]+");',
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 3, "牛乳": 2, "砂糖": 1}\nAURORA: {}\n'
        "AURORA: 卵\nAURORA: 牛乳\nAURORA: 牛乳\nAURORA: 牛乳\n"
        "AURORA: \nAURORA: \n"
    )


# 📌 行の件数と最初・最後の行
def test_line_counts_and_edges(capsys):
    out = _run(
        r'add lines = join_lines(["卵", "牛乳", "卵焼き"]);'
        r' say pattern_count_lines_matching(lines, "卵");'
        r' say pattern_count_lines_without_matching(lines, "卵");'
        r' say pattern_count_lines_matching(lines, "砂糖");'
        r' say pattern_count_lines_without_matching(lines, "砂糖");'
        r' say pattern_first_line_matching(lines, "卵");'
        r' say pattern_last_line_matching(lines, "卵");'
        r' say pattern_first_line_matching(lines, "砂糖");'
        r' say pattern_last_line_matching(lines, "砂糖");'
        r' say pattern_count_lines_matching("", "卵");'
        r' say pattern_count_lines_without_matching("", "卵");',
        capsys,
    )

    assert out == (
        "AURORA: 2\nAURORA: 1\nAURORA: 0\nAURORA: 3\n"
        "AURORA: 卵\nAURORA: 卵焼き\nAURORA: \nAURORA: \n"
        "AURORA: 0\nAURORA: 0\n"
    )


# 📌 グループの範囲の全件
def test_group_spans_all(capsys):
    out = _run(
        r'add dates = "2026-12-24、2027-01-01";'
        r' say pattern_group_spans_all('
        r'dates, "(?P<year>[0-9]+)-([0-9]+)", "year");'
        r' say pattern_group_spans_all('
        r'dates, "(?P<year>[0-9]+)-([0-9]+)", 2);'
        r' say pattern_group_spans_all(dates, "[0-9]+-[0-9]+", 0);'
        r' say pattern_group_spans_all("卵、牛乳卵", "(牛乳)?卵", 1);'
        r' say pattern_group_spans_all("卵", "([0-9]+)", 1);',
        capsys,
    )

    assert out == (
        "AURORA: [[0, 4], [11, 15]]\n"
        "AURORA: [[5, 7], [16, 18]]\n"
        "AURORA: [[0, 7], [11, 18]]\n"
        "AURORA: [[], [2, 4]]\nAURORA: []\n"
    )


# 📌 形の違う入力は行番号付きの日本語エラー
def test_pattern_expansion5_errors():
    assert "文字列だけ" in _error(
        r'say pattern_take_matches(1, "[0-9]+", 1);'
    )
    assert "件数は0 以上の整数" in _error(
        r'say pattern_drop_matches("卵12個", "[0-9]+", -1);'
    )
    assert "開始の何番目かは1 以上の整数" in _error(
        r'say pattern_matches_between("卵12個", "[0-9]+", 0, 1);'
    )
    assert "終了の何番目かは開始の何番目か以上" in _error(
        r'say pattern_remove_between("卵12個", "[0-9]+", 2, 1);'
    )
    assert "置き換える文字列は文字列" in _error(
        r'say pattern_replace_between("卵12個", "[0-9]+", 1, 1, 1);'
    )
    assert "パターンは文字列" in _error(
        r'say pattern_match_frequencies("卵", 1);'
    )
    assert "対応するグループがありません" in _error(
        r'say pattern_group_spans_all("2026-12", "([0-9]+)", 2);'
    )
    assert "グループは 0 以上の整数か名前" in _error(
        r'say pattern_group_spans_all("2026-12", "([0-9]+)", true);'
    )
    assert "使えません" in _error(
        r'say pattern_first_line_matching("卵", "卵", "x");'
    )


def test_pattern_expansion5_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_matches_between("卵12個", "[0-9]+", 2, 1); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_take_matches(text, pattern, count) '
        r'{ serve "自前"; }'
        r' say pattern_take_matches("卵12個", "[0-9]+", 1);',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'pattern_take_matches("卵12個", "[0-9]+", 1)',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "pattern_take_matches" in out
    assert "pattern_group_spans_all" in out


def test_cli_e2e_selecting(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/selecting.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "牛乳X本" in result.stdout
