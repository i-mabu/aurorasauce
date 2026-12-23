"""Phase 75 正規表現の拡充 4 のテスト（#75）。

pattern_longest_match / pattern_shortest_match /
pattern_unique_matches / pattern_match_lengths /
pattern_total_match_length / pattern_match_ratio /
pattern_lines_without_matching / pattern_join_matches（抽出と
集計）、pattern_remove_nth（置換）、pattern_find_all_from /
pattern_count_from / pattern_group_span / pattern_has_group
（位置とグループ）を確認する。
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


# 📌 最長・最短・重複なし・長さの集計
def test_longest_and_shortest_match(capsys):
    out = _run(
        r'say pattern_longest_match("卵12個、牛乳3本、砂糖100g",'
        r' "[0-9]+");'
        r' say pattern_shortest_match("卵12個、牛乳3本、砂糖100g",'
        r' "[0-9]+");'
        r' say pattern_longest_match("ab12cd34", "[0-9]+");'
        r' say pattern_shortest_match("ab12cd3", "[0-9]+");'
        r' say pattern_longest_match("卵", "[0-9]+");'
        r' say pattern_shortest_match("卵", "[0-9]+");'
        r' say pattern_longest_match("Aurora aurora", "aurora", "i");',
        capsys,
    )

    assert out == (
        "AURORA: 100\nAURORA: 3\nAURORA: 12\nAURORA: 3\n"
        "AURORA: \nAURORA: \nAURORA: Aurora\n"
    )


def test_unique_matches_and_lengths(capsys):
    out = _run(
        r'say pattern_unique_matches("卵、牛乳、卵、砂糖、牛乳",'
        r' "卵|牛乳|砂糖");'
        r' say pattern_unique_matches("卵", "[0-9]+");'
        r' say pattern_match_lengths("卵12個、牛乳3本、砂糖100g",'
        r' "[0-9]+");'
        r' say pattern_match_lengths("卵", "[0-9]+");'
        r' say pattern_total_match_length("卵12個、牛乳3本",'
        r' "[0-9]+");'
        r' say pattern_total_match_length("卵", "[0-9]+");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "砂糖"]\nAURORA: []\n'
        "AURORA: [2, 1, 3]\nAURORA: []\nAURORA: 3\nAURORA: 0\n"
    )


def test_match_ratio(capsys):
    out = _run(
        r'say pattern_match_ratio("卵12個", "[0-9]+");'
        r' say pattern_match_ratio("卵", "[0-9]+");'
        r' say pattern_match_ratio("", "[0-9]*");'
        r' say pattern_match_ratio("1212", "[0-9]+");',
        capsys,
    )

    assert out == "AURORA: 0.5\nAURORA: 0.0\nAURORA: 0.0\nAURORA: 1.0\n"


# 📌 一致しない行と一致のつなぎ
def test_lines_without_matching(capsys):
    out = _run(
        r'add lines = join_lines(["卵", "牛乳", "卵焼き"]);'
        r' say pattern_lines_without_matching(lines, "卵");'
        r' say pattern_lines_without_matching(lines, "砂糖");'
        r' say pattern_lines_without_matching("", "卵");',
        capsys,
    )

    assert out == (
        'AURORA: ["牛乳"]\n'
        'AURORA: ["卵", "牛乳", "卵焼き"]\n'
        "AURORA: []\n"
    )


def test_join_matches(capsys):
    out = _run(
        r'say pattern_join_matches("卵12個、牛乳3本、砂糖100g",'
        r' "[0-9]+", "-");'
        r' say pattern_join_matches("卵12個、牛乳3本", "[0-9]+", "");'
        r' say pattern_join_matches("卵", "[0-9]+", "-");'
        r' say pattern_join_matches("Aurora aurora", "aurora", "/", "i");',
        capsys,
    )

    assert out == "AURORA: 12-3-100\nAURORA: 123\nAURORA: \nAURORA: Aurora/aurora\n"


# 📌 n 番目の取り除き
def test_remove_nth(capsys):
    out = _run(
        r'say pattern_remove_nth("卵12個、牛乳3本、卵2個", "卵", 2);'
        r' say pattern_remove_nth("卵12個、牛乳3本、卵2個", "卵", 1);'
        r' say pattern_remove_nth("卵", "卵", 3);'
        r' say pattern_remove_nth("Aurora aurora", "aurora", 2, "i");',
        capsys,
    )

    assert out == (
        "AURORA: 卵12個、牛乳3本、2個\n"
        "AURORA: 12個、牛乳3本、卵2個\n"
        "AURORA: 卵\n"
        "AURORA: Aurora \n"
    )


# 📌 位置からの全件と件数
def test_find_all_and_count_from(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個";'
        r' say pattern_find_all_from(memo, "[0-9]+", 0);'
        r' say pattern_find_all_from(memo, "[0-9]+", 6);'
        r' say pattern_find_all_from(memo, "[0-9]+", 13);'
        r' say pattern_count_from(memo, "[0-9]+", 0);'
        r' say pattern_count_from(memo, "[0-9]+", 6);'
        r' say pattern_count_from(memo, "砂糖", 0);',
        capsys,
    )

    assert out == (
        'AURORA: ["12", "3", "2"]\nAURORA: ["3", "2"]\n'
        "AURORA: []\nAURORA: 3\nAURORA: 2\nAURORA: 0\n"
    )


# 📌 グループの範囲と有無
def test_group_span(capsys):
    out = _run(
        r'add date = "2026-12-24";'
        r' say pattern_group_span(date, "([0-9]+)-([0-9]+)", 0);'
        r' say pattern_group_span(date, "([0-9]+)-([0-9]+)", 2);'
        r' say pattern_group_span('
        r'date, "(?P<year>[0-9]+)-(?P<month>[0-9]+)", "month");'
        r' say pattern_group_span("卵", "([0-9]+)", 1);'
        r' say pattern_group_span("卵", "(牛乳)?卵", 1);',
        capsys,
    )

    assert out == (
        "AURORA: [0, 7]\nAURORA: [5, 7]\nAURORA: [5, 7]\n"
        "AURORA: []\nAURORA: []\n"
    )


def test_has_group(capsys):
    out = _run(
        r'add pattern = "(?P<year>[0-9]+)-([0-9]+)";'
        r' say pattern_has_group(pattern, 0);'
        r' say pattern_has_group(pattern, 2);'
        r' say pattern_has_group(pattern, 3);'
        r' say pattern_has_group(pattern, "year");'
        r' say pattern_has_group(pattern, "month");'
        r' say pattern_has_group("[0-9]+", 1);',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: true\nAURORA: false\nAURORA: false\n"
    )


# 📌 形の違う入力は行番号付きの日本語エラー
def test_pattern_expansion4_errors():
    assert "文字列だけ" in _error(
        r'say pattern_longest_match(1, "[0-9]+");'
    )
    assert "パターンは文字列" in _error(
        r'say pattern_unique_matches("卵", 1);'
    )
    assert "区切りは文字列" in _error(
        r'say pattern_join_matches("卵12個", "[0-9]+", 1);'
    )
    assert "何番目かは1 以上の整数" in _error(
        r'say pattern_remove_nth("卵", "卵", 0);'
    )
    assert "開始位置は 0 から" in _error(
        r'say pattern_find_all_from("卵", "卵", 2);'
    )
    assert "開始位置は0 以上の整数" in _error(
        r'say pattern_count_from("卵", "卵", -1);'
    )
    assert "対応するグループがありません" in _error(
        r'say pattern_group_span("2026-12", "([0-9]+)", 2);'
    )
    assert "グループは 0 以上の整数か名前" in _error(
        r'say pattern_has_group("([0-9]+)", true);'
    )
    assert "グループは 0 以上の整数か名前" in _error(
        r'say pattern_has_group("([0-9]+)", "");'
    )
    assert "使えません" in _error(
        r'say pattern_match_ratio("卵12個", "[0-9]+", "x");'
    )


def test_pattern_expansion4_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_remove_nth("卵", "卵", 0); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_longest_match(text, pattern) { serve "自前"; }'
        r' say pattern_longest_match("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'pattern_longest_match("卵12個", "[0-9]+")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "pattern_longest_match" in out
    assert "pattern_has_group" in out


def test_cli_e2e_highlighting(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/highlighting.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "12-3-2-100" in result.stdout
