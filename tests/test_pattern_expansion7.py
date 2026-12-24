"""Phase 108 正規表現の拡充 7 のテスト（#108）。

pattern_matches_are_unique / pattern_all_matches_same
（重複と同一の判定）、pattern_longest_matches /
pattern_shortest_matches（最長・最短の全件）、
pattern_matches_of_length / pattern_matches_containing /
pattern_matches_starting_with / pattern_matches_ending_with
（長さ・部分・接頭辞・接尾辞での抽出）、
pattern_mask_first / pattern_mask_last
（最初・最後の一致のマスク）、
pattern_remove_lines_without_matching
（一致しない行の取り除き）、
pattern_line_numbers_matching（一致する行番号）、
pattern_average_match_length（一致の長さの平均）を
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


# 📌 重複と同一の判定
def test_unique_and_same(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵12個";'
        r' say pattern_matches_are_unique(memo, "[0-9]+");'
        r' say pattern_matches_are_unique("卵12個、牛乳3本", "[0-9]+");'
        r' say pattern_matches_are_unique("卵", "[0-9]+");'
        r' say pattern_all_matches_same(memo, "[0-9]+");'
        r' say pattern_all_matches_same("卵12個、牛乳12本", "[0-9]+");'
        r' say pattern_all_matches_same("卵", "[0-9]+");'
        r' say pattern_all_matches_same("Aurora aurora", "aurora", "i");',
        capsys,
    )

    assert out == (
        "AURORA: false\nAURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: true\nAURORA: true\n"
        "AURORA: false\n"
    )


# 📌 最長・最短の全件
def test_longest_and_shortest_matches(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個、砂糖100g、塩100g";'
        r' say pattern_longest_matches(memo, "[0-9]+");'
        r' say pattern_shortest_matches(memo, "[0-9]+");'
        r' say pattern_longest_matches("卵", "[0-9]+");'
        r' say pattern_shortest_matches("卵", "[0-9]+");',
        capsys,
    )

    assert out == (
        'AURORA: ["100", "100"]\nAURORA: ["3", "2"]\n'
        "AURORA: []\nAURORA: []\n"
    )


# 📌 長さでの抽出
def test_matches_of_length(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵12個、砂糖100g";'
        r' say pattern_matches_of_length(memo, "[0-9]+", 2);'
        r' say pattern_matches_of_length(memo, "[0-9]+", 0);'
        r' say pattern_matches_of_length("卵", "[0-9]*", 0);',
        capsys,
    )

    assert out == (
        'AURORA: ["12", "12"]\nAURORA: []\n'
        'AURORA: ["", ""]\n'
    )


# 📌 部分・接頭辞・接尾辞での抽出
def test_matches_by_text(capsys):
    out = _run(
        r'add memo = "ab12 cd34 ef12";'
        r' say pattern_matches_containing(memo, "[a-z]+[0-9]+", "12");'
        r' say pattern_matches_containing(memo, "[a-z]+[0-9]+", "");'
        r' say pattern_matches_starting_with(memo, "[a-z]+[0-9]+", "ab");'
        r' say pattern_matches_ending_with(memo, "[a-z]+[0-9]+", "34");'
        r' say pattern_matches_starting_with(memo, "[a-z]+[0-9]+", "zz");',
        capsys,
    )

    assert out == (
        'AURORA: ["ab12", "ef12"]\n'
        'AURORA: ["ab12", "cd34", "ef12"]\n'
        'AURORA: ["ab12"]\nAURORA: ["cd34"]\nAURORA: []\n'
    )


# 📌 最初・最後の一致のマスク
def test_mask_first_and_last(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、砂糖100g";'
        r' say pattern_mask_first(memo, "[0-9]+");'
        r' say pattern_mask_last(memo, "[0-9]+");'
        r' say pattern_mask_last(memo, "[0-9]+", "#");'
        r' say pattern_mask_first("卵", "[0-9]+");'
        r' say pattern_mask_last("卵", "[0-9]*");'
        r' say pattern_mask_first("Aurora aurora", "aurora", "#", "i");',
        capsys,
    )

    assert out == (
        "AURORA: 卵**個、牛乳3本、砂糖100g\n"
        "AURORA: 卵12個、牛乳3本、砂糖***g\n"
        "AURORA: 卵12個、牛乳3本、砂糖###g\n"
        "AURORA: 卵\nAURORA: 卵\n"
        "AURORA: ###### aurora\n"
    )


# 📌 一致しない行の取り除きと行番号
def test_lines_without_and_numbers(capsys):
    out = _run(
        r'add lines = join_lines(["卵", "牛乳", "卵焼き"]);'
        r' say pattern_remove_lines_without_matching(lines, "卵");'
        r' say pattern_remove_lines_without_matching(lines, "砂糖");'
        r' say pattern_remove_lines_without_matching("", "卵");'
        r' say pattern_line_numbers_matching(lines, "卵");'
        r' say pattern_line_numbers_matching(lines, "砂糖");'
        r' say pattern_line_numbers_matching("", "卵");',
        capsys,
    )

    assert out == (
        "AURORA: 卵\n卵焼き\nAURORA: \nAURORA: \n"
        "AURORA: [1, 3]\nAURORA: []\nAURORA: []\n"
    )


# 📌 一致の長さの平均
def test_average_match_length(capsys):
    out = _run(
        r'say pattern_average_match_length("卵12個、牛乳3本", "[0-9]+");'
        r' say pattern_average_match_length("卵12個、牛乳3本、砂糖100g", "[0-9]+");'
        r' say pattern_average_match_length("卵", "[0-9]+");',
        capsys,
    )

    assert out == "AURORA: 1.5\nAURORA: 2.0\nAURORA: 0.0\n"


# 📌 形の違う入力は行番号付きの日本語エラー
def test_pattern_expansion7_errors():
    assert "文字列だけ" in _error(
        r'say pattern_longest_matches(1, "[0-9]+");'
    )
    assert "長さは0 以上の整数" in _error(
        r'say pattern_matches_of_length("卵12個", "[0-9]+", -1);'
    )
    assert "部分は文字列" in _error(
        r'say pattern_matches_containing("卵12個", "[0-9]+", 1);'
    )
    assert "接頭辞は文字列" in _error(
        r'say pattern_matches_starting_with("卵12個", "[0-9]+", 1);'
    )
    assert "接尾辞は文字列" in _error(
        r'say pattern_matches_ending_with("卵12個", "[0-9]+", 1);'
    )
    assert "伏せる文字は 1 文字" in _error(
        r'say pattern_mask_first("卵12個", "[0-9]+", "##");'
    )
    assert "パターンは文字列" in _error(
        r'say pattern_average_match_length("卵", 1);'
    )
    assert "使えません" in _error(
        r'say pattern_line_numbers_matching("卵", "卵", "x");'
    )


def test_pattern_expansion7_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_matches_of_length("卵", "[0-9]+", -1); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_longest_matches(text, pattern) '
        r'{ serve "自前"; }'
        r' say pattern_longest_matches("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'pattern_longest_matches("卵12個", "[0-9]+")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "pattern_matches_are_unique" in out
    assert "pattern_average_match_length" in out


def test_cli_e2e_sifting(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/sifting.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "長さは 0 以上です" in result.stdout
