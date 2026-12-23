"""Phase 64 正規表現の拡充 3 のテスト（#64）。

pattern_matches_at / pattern_any_line_matches /
pattern_all_lines_match / pattern_group_count /
pattern_group_names（判定）、pattern_before / pattern_after /
pattern_group_all / pattern_find_nth（抽出）、
pattern_replace_nth / pattern_remove_first /
pattern_remove_last / pattern_wrap_matches（置換）を確認する。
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


# 📌 判定（位置・行・グループの情報）
def test_matches_at_checks_position(capsys):
    out = _run(
        r'say pattern_matches_at("卵12個", "[0-9]+", 1);'
        r' say pattern_matches_at("卵12個", "[0-9]+", 0);'
        r' say pattern_matches_at("卵12個", "個", 3);'
        r' say pattern_matches_at("卵", "(牛乳)*", 1);'
        r' say pattern_matches_at("Aurora", "aurora", 0, "i");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: true\n"
    )


def test_line_matches(capsys):
    out = _run(
        r'add lines = join_lines(["卵", "牛乳", "卵焼き"]);'
        r' say pattern_any_line_matches(lines, "牛乳");'
        r' say pattern_any_line_matches(lines, "砂糖");'
        r' say pattern_all_lines_match(lines, "卵");'
        r' say pattern_all_lines_match('
        r'join_lines(["卵", "卵焼き"]), "卵");'
        r' say pattern_any_line_matches("", "卵");'
        r' say pattern_all_lines_match("", "卵");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: true\nAURORA: false\nAURORA: false\n"
    )


def test_group_count_and_names(capsys):
    out = _run(
        r'say pattern_group_count("([0-9]+)-([0-9]+)");'
        r' say pattern_group_count("[0-9]+");'
        r' say pattern_group_count("(?:卵|牛乳)([0-9]+)");'
        r' say pattern_group_names('
        r'"(?P<year>[0-9]+)-(?P<month>[0-9]+)");'
        r' say pattern_group_names("([0-9]+)");',
        capsys,
    )

    assert out == (
        'AURORA: 2\nAURORA: 0\nAURORA: 1\n'
        'AURORA: ["year", "month"]\nAURORA: []\n'
    )


# 📌 抽出（前後・グループ全件・n 番目）
def test_before_and_after(capsys):
    out = _run(
        r'say pattern_before("卵12個", "[0-9]+");'
        r' say pattern_after("卵12個", "[0-9]+");'
        r' say pattern_before("卵", "[0-9]+");'
        r' say pattern_after("卵", "[0-9]+");'
        r' say pattern_before("12個", "[0-9]+");'
        r' say pattern_after("卵12", "[0-9]+");',
        capsys,
    )

    assert out == (
        "AURORA: 卵\nAURORA: 個\nAURORA: 卵\n"
        "AURORA: \nAURORA: \nAURORA: \n"
    )


def test_group_all(capsys):
    out = _run(
        r'add dates = "2026-12-23、2027-01-01";'
        r' say pattern_group_all('
        r'dates, "([0-9]+)-([0-9]+)-([0-9]+)", 2);'
        r' say pattern_group_all('
        r'dates, "(?P<year>[0-9]+)-[0-9]+-[0-9]+", "year");'
        r' say pattern_group_all("卵、牛乳3", "([0-9]+)?", 1);'
        r' say pattern_group_all("卵", "[0-9]+", 0);',
        capsys,
    )

    assert out == (
        'AURORA: ["12", "01"]\nAURORA: ["2026", "2027"]\n'
        'AURORA: ["", "", "", "", "3", ""]\nAURORA: []\n'
    )


def test_find_nth(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個";'
        r' say pattern_find_nth(memo, "[0-9]+", 1);'
        r' say pattern_find_nth(memo, "[0-9]+", 3);'
        r' say pattern_find_nth(memo, "[0-9]+", 4);'
        r' say pattern_find_nth("Aurora aurora", "aurora", 2, "i");',
        capsys,
    )

    assert out == "AURORA: 12\nAURORA: 2\nAURORA: \nAURORA: aurora\n"


# 📌 置換（n 番目・最初と最後の除去・囲み）
def test_replace_nth(capsys):
    out = _run(
        r'add memo = "卵12個、牛乳3本、卵2個";'
        r' say pattern_replace_nth(memo, "[0-9]+", "○", 2);'
        r' say pattern_replace_nth(memo, "[0-9]+", "○", 4);'
        r' say pattern_replace_nth('
        r'"2026-12-23", "([0-9]+)-([0-9]+)", "$2/$1", 1);'
        r' say pattern_replace_nth("Aurora aurora", "aurora", "x", 2, "i");',
        capsys,
    )

    assert out == (
        "AURORA: 卵12個、牛乳○本、卵2個\n"
        "AURORA: 卵12個、牛乳3本、卵2個\n"
        "AURORA: 12/2026-23\nAURORA: Aurora x\n"
    )


def test_remove_first_and_last(capsys):
    out = _run(
        r'add memo = "卵、卵、卵";'
        r' say pattern_remove_first(memo, "卵、");'
        r' say pattern_remove_last(memo, "、卵");'
        r' say pattern_remove_first("卵", "[0-9]+");'
        r' say pattern_remove_last("Aurora aurora", "aurora", "i");',
        capsys,
    )

    assert out == (
        "AURORA: 卵、卵\nAURORA: 卵、卵\n"
        "AURORA: 卵\nAURORA: Aurora \n"
    )


def test_wrap_matches(capsys):
    out = _run(
        r'say pattern_wrap_matches("卵12個、牛乳3本", "[0-9]+", "【", "】");'
        r' say pattern_wrap_matches("卵", "[0-9]+", "【", "】");'
        r' say pattern_wrap_matches("ab", "x*", "<", ">");'
        r' say pattern_wrap_matches("Aurora", "aurora", "[", "]", "i");',
        capsys,
    )

    assert out == (
        "AURORA: 卵【12】個、牛乳【3】本\nAURORA: 卵\n"
        "AURORA: <>a<>b<>\nAURORA: [Aurora]\n"
    )


# 📌 形の違いは行番号付きの日本語エラー
def test_shape_errors():
    cases = [
        (r'say pattern_matches_at("卵", "卵", -1);', "位置は0 以上"),
        (r'say pattern_matches_at("卵", "卵", 2);', "0 から 1 まで"),
        (r'say pattern_matches_at("卵", "卵", 0.5);', "位置は0 以上"),
        (r'say pattern_find_nth("卵", "卵", 0);', "何番目かは1 以上"),
        (
            r'say pattern_replace_nth("卵", "卵", "x", 0);',
            "何番目かは1 以上",
        ),
        (
            r'say pattern_group_all("卵1", "([0-9]+)", 2);',
            "対応するグループがありません",
        ),
        (
            r'say pattern_group_all("卵1", "([0-9]+)", "month");',
            "対応するグループがありません",
        ),
        (
            r'say pattern_wrap_matches("卵", "卵", 1, "】");',
            "前に付ける文字列は文字列",
        ),
        (
            r'say pattern_wrap_matches("卵", "卵", "【", 1);',
            "後ろに付ける文字列は文字列",
        ),
        (r'say pattern_group_count(1);', "パターンは文字列"),
        (r'say pattern_group_names("");', "パターンは空にできません"),
        (
            r'say pattern_before("卵", "(a+)+");',
            "重すぎる",
        ),
        (r'say pattern_after(1, "卵");', "文字列だけです"),
    ]
    for source, fragment in cases:
        message = _error(source)
        assert message.startswith("line 1: "), (source, message)
        assert fragment in message, (source, message)


def test_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_find_nth("卵", "卵", 0); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_before(text, pattern) { serve "自前"; }'
        r' say pattern_before("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'pattern_matches_at("卵12個", "[0-9]+", 1)',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "pattern_matches_at" in out
    assert "pattern_wrap_matches" in out


def test_cli_e2e_marking(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/marking.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "卵【12】個" in result.stdout
