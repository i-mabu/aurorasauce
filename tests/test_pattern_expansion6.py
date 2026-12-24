"""Phase 97 正規表現の拡充 6 のテスト（#97）。

pattern_has_at_least / pattern_has_at_most /
pattern_has_exactly（件数の判定）、pattern_sort_matches /
pattern_reverse_matches（並び替えと逆順）、
pattern_matches_min_length / pattern_matches_max_length
（長さでの抽出）、pattern_gaps / pattern_gap_lengths
（一致の間の部分）、pattern_before_last /
pattern_after_last（最後の一致の前後）、
pattern_named_group_all（名前付きグループの全件）、
pattern_remove_lines_matching（一致する行の取り除き）を
確認する。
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


# 📌 件数の判定
def test_has_count(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個";'
        r' say pattern_has_at_least(memo, "[0-9]+", 3);'
        r' say pattern_has_at_least(memo, "[0-9]+", 4);'
        r' say pattern_has_at_least(memo, "[0-9]+", 0);'
        r' say pattern_has_at_most(memo, "[0-9]+", 3);'
        r' say pattern_has_at_most(memo, "[0-9]+", 2);'
        r' say pattern_has_exactly(memo, "[0-9]+", 3);'
        r' say pattern_has_exactly("卵", "[0-9]+", 0);'
        r' say pattern_has_exactly("Aurora aurora", "aurora", 2, "i");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: true\n"
    )


# 📌 一致の並び替えと逆順
def test_sort_and_reverse_matches(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個、砂糖100g";'
        r' say pattern_sort_matches(memo, "[0-9]+");'
        r' say pattern_reverse_matches(memo, "[0-9]+");'
        r' say pattern_sort_matches("卵", "[0-9]+");'
        r' say pattern_reverse_matches("卵", "[0-9]+");',
        capsys,
    )

    assert out == (
        'AURORA: ["100", "12", "2", "3"]\n'
        'AURORA: ["100", "2", "3", "12"]\n'
        "AURORA: []\nAURORA: []\n"
    )


# 📌 長さでの抽出
def test_matches_by_length(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個、砂糖100g";'
        r' say pattern_matches_min_length(memo, "[0-9]+", 2);'
        r' say pattern_matches_max_length(memo, "[0-9]+", 2);'
        r' say pattern_matches_min_length(memo, "[0-9]+", 0);'
        r' say pattern_matches_max_length(memo, "[0-9]+", 0);',
        capsys,
    )

    assert out == (
        'AURORA: ["12", "100"]\nAURORA: ["12", "3", "2"]\n'
        'AURORA: ["12", "3", "2", "100"]\nAURORA: []\n'
    )


# 📌 一致の間の部分とその長さ
def test_gaps(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個";'
        r' say pattern_gaps(memo, "[0-9]+");'
        r' say pattern_gap_lengths(memo, "[0-9]+");'
        r' say pattern_gaps("卵12個", "[0-9]+");'
        r' say pattern_gap_lengths("卵", "[0-9]+");'
        r' say pattern_gaps("12", "[0-9]+");',
        capsys,
    )

    assert out == (
        'AURORA: ["個、牛乳", "本、卵"]\nAURORA: [4, 3]\n'
        "AURORA: []\nAURORA: []\nAURORA: []\n"
    )


# 📌 最後の一致の前後
def test_before_and_after_last(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個";'
        r' say pattern_before_last(memo, "[0-9]+");'
        r' say pattern_after_last(memo, "[0-9]+");'
        r' say pattern_before_last("卵", "[0-9]+");'
        r' say pattern_after_last("卵", "[0-9]+");',
        capsys,
    )

    assert out == (
        "AURORA: 卵12個、牛乳3本、卵\nAURORA: 個\n"
        "AURORA: 卵\nAURORA: \n"
    )


# 📌 名前付きグループの全件
def test_named_group_all(capsys):
    out = _run(
        r'say pattern_named_group_all('
        r'"2026-12-24、2027-01-01", "(?P<year>[0-9]+)-[0-9]+", "year");'
        r' say pattern_named_group_all("卵、牛乳卵", "(?P<milk>牛乳)?卵", "milk");'
        r' say pattern_named_group_all("卵", "(?P<year>[0-9]+)", "year");',
        capsys,
    )

    assert out == (
        'AURORA: ["2026", "2027"]\nAURORA: ["", "牛乳"]\n'
        "AURORA: []\n"
    )


# 📌 一致する行の取り除き
def test_remove_lines_matching(capsys):
    out = _run(
        r'add lines = join_lines(["卵", "牛乳", "卵焼き"]);'
        r' say pattern_remove_lines_matching(lines, "卵");'
        r' say pattern_remove_lines_matching(lines, "砂糖");'
        r' say pattern_remove_lines_matching("", "卵");',
        capsys,
    )

    assert out == "AURORA: 牛乳\nAURORA: 卵\n牛乳\n卵焼き\nAURORA: \n"


# 📌 形の違う入力は行番号付きの日本語エラー
def test_pattern_expansion6_errors():
    assert "文字列だけ" in _error(
        r'say pattern_sort_matches(1, "[0-9]+");'
    )
    assert "件数は0 以上の整数" in _error(
        r'say pattern_has_at_least("卵12個", "[0-9]+", -1);'
    )
    assert "長さは0 以上の整数" in _error(
        r'say pattern_matches_min_length("卵12個", "[0-9]+", 1.5);'
    )
    assert "パターンは文字列" in _error(
        r'say pattern_gaps("卵", 1);'
    )
    assert "グループは名前" in _error(
        r'say pattern_named_group_all("2026-12", "([0-9]+)", 1);'
    )
    assert "対応するグループがありません" in _error(
        r'say pattern_named_group_all("2026-12", "(?P<year>[0-9]+)", "month");'
    )
    assert "使えません" in _error(
        r'say pattern_before_last("卵", "卵", "x");'
    )


def test_pattern_expansion6_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_has_exactly("卵", "[0-9]+", -1); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_sort_matches(text, pattern) '
        r'{ serve "自前"; }'
        r' say pattern_sort_matches("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'pattern_sort_matches("卵12個", "[0-9]+")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "pattern_has_at_least" in out
    assert "pattern_remove_lines_matching" in out


def test_cli_e2e_filtering(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/filtering.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "その名前のグループはありません" in result.stdout
