"""Phase 42 正規表現の拡充のテスト（#42）。

pattern_count / pattern_find_last / pattern_position /
pattern_last_position / pattern_groups_all /
pattern_named_groups（検索）、pattern_replace_first /
pattern_replace_times / pattern_remove（置換）、
pattern_split_limit（分割）、pattern_escape /
is_valid_pattern（変換と検証）を確認する。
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


# 📌 検索（数・最後・位置・グループ）
def test_count_counts_matches(capsys):
    out = _run(
        r'say pattern_count("卵12個、牛乳3本、卵2個", "卵");'
        r' say pattern_count("卵12個", "[0-9]+");'
        r' say pattern_count("卵", "牛乳");'
        r' say pattern_count("Aurora aurora", "aurora", "i");',
        capsys,
    )

    assert out == "AURORA: 2\nAURORA: 1\nAURORA: 0\nAURORA: 2\n"


def test_find_last_returns_last_match_or_empty(capsys):
    out = _run(
        r'say pattern_find_last("卵12個、牛乳3本、卵2個", "[0-9]+個");'
        r' say pattern_find_last("卵", "[0-9]+");',
        capsys,
    )

    assert out == "AURORA: 2個\nAURORA: \n"


def test_positions_are_zero_based_or_minus_one(capsys):
    out = _run(
        r'say pattern_position("卵12個、牛乳3本", "牛乳");'
        r' say pattern_last_position("卵12個、卵2個", "卵");'
        r' say pattern_position("卵", "牛乳");'
        r' say pattern_last_position("卵", "牛乳");'
        r' say pattern_position("abc", "x*");',
        capsys,
    )

    assert out == (
        "AURORA: 5\nAURORA: 5\nAURORA: -1\nAURORA: -1\nAURORA: 0\n"
    )


def test_groups_all_returns_every_match(capsys):
    out = _run(
        r'say pattern_groups_all("2026-12、2027-01", "([0-9]+)-([0-9]+)");'
        r' say pattern_groups_all("卵", "[0-9]+");'
        r' say pattern_groups_all("卵2個", "卵([0-9]+)?個");',
        capsys,
    )

    assert out == (
        'AURORA: [["2026-12", "2026", "12"], '
        '["2027-01", "2027", "01"]]\n'
        "AURORA: []\n"
        'AURORA: [["卵2個", "2"]]\n'
    )


def test_named_groups_returns_dict(capsys):
    out = _run(
        r'say pattern_named_groups("2026-12-23",'
        r' "(?P<year>[0-9]+)-(?P<month>[0-9]+)-(?P<day>[0-9]+)");'
        r' say pattern_named_groups("卵", "(?P<count>[0-9]+)");'
        r' say pattern_named_groups("卵個", "卵(?P<count>[0-9]+)?個");',
        capsys,
    )

    assert out == (
        'AURORA: {"year": "2026", "month": "12", "day": "23"}\n'
        "AURORA: {}\n"
        'AURORA: {"count": ""}\n'
    )


# 📌 置換（最初・回数・取り除き）
def test_replace_first_replaces_only_first(capsys):
    out = _run(
        r'say pattern_replace_first("卵12個、卵2個", "卵", "たまご");'
        r' say pattern_replace_first("2026-12-23",'
        r' "([0-9]+)-([0-9]+)-([0-9]+)", "$1年$2月$3日");'
        r' say pattern_replace_first("卵", "牛乳", "たまご");',
        capsys,
    )

    assert out == (
        "AURORA: たまご12個、卵2個\n"
        "AURORA: 2026年12月23日\n"
        "AURORA: 卵\n"
    )


def test_replace_times_limits_count(capsys):
    out = _run(
        r'say pattern_replace_times("卵12個、牛乳3本、卵2個",'
        r' "[0-9]+", "○", 2);'
        r' say pattern_replace_times("卵、卵", "卵", "たまご", 0);'
        r' say pattern_replace_times("卵、卵", "卵", "たまご", 5);'
        r' say pattern_replace_times("Aurora aurora",'
        r' "aurora", "オーロラ", 1, "i");',
        capsys,
    )

    assert out == (
        "AURORA: 卵○個、牛乳○本、卵2個\n"
        "AURORA: 卵、卵\n"
        "AURORA: たまご、たまご\n"
        "AURORA: オーロラ aurora\n"
    )


def test_remove_deletes_every_match(capsys):
    out = _run(
        r'say pattern_remove("卵12個、牛乳3本", "[0-9]+");'
        r' say pattern_remove("卵", "牛乳");',
        capsys,
    )

    assert out == "AURORA: 卵個、牛乳本\nAURORA: 卵\n"


# 📌 分割（件数の上限）
def test_split_limit_keeps_rest(capsys):
    out = _run(
        r'say pattern_split_limit("卵、牛乳、小麦粉、砂糖", "、", 3);'
        r' say pattern_split_limit("卵、牛乳", "、", 1);'
        r' say pattern_split_limit("卵、牛乳", "、", 5);'
        r' say pattern_split_limit("卵,牛乳;小麦粉", "[,;]", 2);',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "小麦粉、砂糖"]\n'
        'AURORA: ["卵、牛乳"]\n'
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["卵", "牛乳;小麦粉"]\n'
    )


# 📌 変換と検証（pattern_escape / is_valid_pattern）
def test_escape_makes_literal_pattern(capsys):
    out = _run(
        r'say pattern_escape("1+1=2?");'
        r' say pattern_escape("卵");'
        r' say pattern_escape("");'
        r' say pattern_matches("1+1=2?", pattern_escape("1+1"));'
        r' say pattern_full_matches("a.c", pattern_escape("a.c"));'
        r' say pattern_full_matches("abc", pattern_escape("a.c"));',
        capsys,
    )

    assert out == (
        "AURORA: 1\\+1=2\\?\n"
        "AURORA: 卵\n"
        "AURORA: \n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


def test_is_valid_pattern(capsys):
    out = _run(
        r'say is_valid_pattern("[0-9]+");'
        r' say is_valid_pattern("([0-9]+");'
        r' say is_valid_pattern("");'
        r' say is_valid_pattern("(a+)+");'
        r' say is_valid_pattern("aurora", "i");'
        r' say is_valid_pattern("aurora", "x");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: false\nAURORA: true\nAURORA: false\n"
    )


# 📌 エラー（行番号付き日本語、try / rescue 可）
def test_limit_must_be_integer_in_range():
    assert "置き換える回数は0 以上の整数" in _error(
        r'say pattern_replace_times("卵", "卵", "たまご", -1);'
    )
    assert "置き換える回数は0 以上の整数" in _error(
        r'say pattern_replace_times("卵", "卵", "たまご", 1.5);'
    )
    assert "分ける件数は1 以上の整数" in _error(
        r'say pattern_split_limit("卵、牛乳", "、", 0);'
    )
    assert "分ける件数は1 以上の整数" in _error(
        r'say pattern_split_limit("卵、牛乳", "、", "2");'
    )
    assert "分ける件数は1 以上の整数" in _error(
        r'say pattern_split_limit("卵、牛乳", "、", true);'
    )


def test_wrong_types_are_errors():
    assert "pattern_count に渡せるのは文字列だけ" in _error(
        r'say pattern_count(12, "[0-9]+");'
    )
    assert "pattern_escape に渡せるのは文字列だけ" in _error(
        r"say pattern_escape(12);"
    )
    assert "is_valid_pattern のパターンは文字列" in _error(
        r"say is_valid_pattern(12);"
    )
    assert "is_valid_pattern の指定は文字列" in _error(
        r'say is_valid_pattern("[0-9]+", 1);'
    )
    assert "置き換える文字列は文字列" in _error(
        r'say pattern_replace_first("卵", "卵", 12);'
    )


def test_heavy_pattern_still_rejected():
    assert "重すぎる" in _error(
        r'say pattern_count("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaab", "(a+)+");'
    )
    assert "重すぎる" in _error(
        r'say pattern_remove("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaab", "(a|aa)+");'
    )


def test_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_split_limit("卵、牛乳", "、", 0); }'
        r' rescue problem { say "件数は1以上です"; }',
        capsys,
    )

    assert out == "AURORA: 件数は1以上です\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_count(text, pattern) { serve "自前"; }'
        r' say pattern_count("卵、卵", "卵");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 対話モードと CLI
def test_repl_help_mentions_expansion(capsys):
    lines = iter(
        [
            'pattern_count("卵、卵", "卵")',
            'is_valid_pattern("[0-9]+")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "pattern_count" in out
    assert "is_valid_pattern" in out


def test_cli_runs_searching_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/searching.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 回数は0以上です" in result.stdout
