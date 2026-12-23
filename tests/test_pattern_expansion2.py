"""Phase 53 正規表現の拡充 2 のテスト（#53）。

pattern_starts_with / pattern_ends_with /
pattern_matches_empty（判定）、pattern_find_from /
pattern_positions / pattern_spans /
pattern_named_groups_all / pattern_group /
pattern_lines_matching / pattern_split_keep（抽出）、
pattern_replace_last / pattern_replace_group /
pattern_mask（置換）を確認する。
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


# 📌 判定（先頭・末尾・空の文字列）
def test_starts_with_matches_only_at_beginning(capsys):
    out = _run(
        r'say pattern_starts_with("12個", "[0-9]+");'
        r' say pattern_starts_with("卵12個", "[0-9]+");'
        r' say pattern_starts_with("Aurora", "aurora", "i");'
        r' say pattern_starts_with("卵", "(牛乳)*");',
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\nAURORA: true\nAURORA: true\n"


def test_ends_with_matches_only_at_end(capsys):
    out = _run(
        r'say pattern_ends_with("卵12個", "[0-9]+個");'
        r' say pattern_ends_with("12個です", "[0-9]+個");'
        r' say pattern_ends_with("aaa", "aa");'
        r' say pattern_ends_with("Aurora", "aurora", "i");'
        r' say pattern_ends_with("卵", "(牛乳)*");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: true\n"
    )


def test_ends_with_keeps_inline_flags(capsys):
    out = _run(
        r'say pattern_ends_with("xABC", "(?i)abc");'
        r' say pattern_ends_with("xABC", "(?#メモ)(?i)abc");'
        r' say pattern_ends_with("xABC", "(?i)(?m)abc");'
        r' say pattern_ends_with("xABC", "(?-i:abc)", "i");'
        r' say pattern_ends_with("xabc", "(?-i:abc)", "i");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: true\n"
    )


def test_matches_empty(capsys):
    out = _run(
        r'say pattern_matches_empty("[0-9]*");'
        r' say pattern_matches_empty("[0-9]+");'
        r' say pattern_matches_empty("卵?");'
        r' say pattern_matches_empty("^$");'
        r' say pattern_matches_empty("aurora", "i");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: false\n"
    )


# 📌 抽出（位置・範囲・グループ・行・分割）
def test_find_from_starts_at_position(capsys):
    out = _run(
        r'say pattern_find_from("卵12個、牛乳3本、卵2個", "[0-9]+", 0);'
        r' say pattern_find_from("卵12個、牛乳3本、卵2個", "[0-9]+", 5);'
        r' say pattern_find_from("卵12個", "[0-9]+", 4);'
        r' say pattern_find_from("卵", "x*", 1);'
        r' say pattern_find_from("Aurora aurora", "aurora", 1, "i");',
        capsys,
    )

    assert out == "AURORA: 12\nAURORA: 3\nAURORA: \nAURORA: \nAURORA: aurora\n"


def test_positions_and_spans(capsys):
    out = _run(
        r'say pattern_positions("卵12個、牛乳3本", "[0-9]+");'
        r' say pattern_spans("卵12個、牛乳3本", "[0-9]+");'
        r' say pattern_positions("卵", "[0-9]+");'
        r' say pattern_spans("卵", "[0-9]+");'
        r' say pattern_positions("ab", "x*");'
        r' say pattern_spans("ab", "x*");',
        capsys,
    )

    assert out == (
        "AURORA: [1, 7]\n"
        "AURORA: [[1, 3], [7, 8]]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [0, 1, 2]\n"
        "AURORA: [[0, 0], [1, 1], [2, 2]]\n"
    )


def test_named_groups_all_returns_every_match(capsys):
    out = _run(
        r'say pattern_named_groups_all("2026-12、2027-01",'
        r' "(?P<year>[0-9]+)-(?P<month>[0-9]+)");'
        r' say pattern_named_groups_all("卵", "(?P<count>[0-9]+)");'
        r' say pattern_named_groups_all("卵個、卵2個",'
        r' "卵(?P<count>[0-9]+)?個");',
        capsys,
    )

    assert out == (
        'AURORA: [{"year": "2026", "month": "12"}, '
        '{"year": "2027", "month": "01"}]\n'
        "AURORA: []\n"
        'AURORA: [{"count": ""}, {"count": "2"}]\n'
    )


def test_group_returns_one_group(capsys):
    out = _run(
        r'say pattern_group("2026-12-23",'
        r' "([0-9]+)-([0-9]+)-([0-9]+)", 0);'
        r' say pattern_group("2026-12-23",'
        r' "([0-9]+)-([0-9]+)-([0-9]+)", 2);'
        r' say pattern_group("2026-12-23",'
        r' "(?P<year>[0-9]+)-(?P<month>[0-9]+)", "month");'
        r' say pattern_group("卵", "([0-9]+)", 1);'
        r' say pattern_group("卵個", "卵([0-9]+)?個", 1.0);',
        capsys,
    )

    assert out == (
        "AURORA: 2026-12-23\nAURORA: 12\nAURORA: 12\n"
        "AURORA: \nAURORA: \n"
    )


def test_lines_matching_keeps_matching_lines(capsys):
    out = _run(
        'say pattern_lines_matching("卵\n牛乳\n卵焼き\n", "卵");'
        'say pattern_lines_matching("卵\r\n牛乳\r卵焼き", "卵");'
        'say pattern_lines_matching("", "卵");'
        'say pattern_lines_matching("Aurora\naurora\n卵", "aurora", "i");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "卵焼き"]\n'
        'AURORA: ["卵", "卵焼き"]\n'
        "AURORA: []\n"
        'AURORA: ["Aurora", "aurora"]\n'
    )


def test_split_keep_keeps_separators(capsys):
    out = _run(
        r'say pattern_split_keep("卵、牛乳、小麦粉", "、");'
        r' say pattern_split_keep("、卵、", "、");'
        r' say pattern_split_keep("卵", "、");'
        r' say pattern_split_keep("卵,牛乳;小麦粉", "[,;]");'
        r' say pattern_split_keep("ab", "x*");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "、", "牛乳", "、", "小麦粉"]\n'
        'AURORA: ["", "、", "卵", "、", ""]\n'
        'AURORA: ["卵"]\n'
        'AURORA: ["卵", ",", "牛乳", ";", "小麦粉"]\n'
        'AURORA: ["", "", "a", "", "b", "", ""]\n'
    )


# 📌 置換（最後・グループ・マスク）
def test_replace_last_replaces_only_last(capsys):
    out = _run(
        r'say pattern_replace_last("卵、卵、卵", "卵", "たまご");'
        r' say pattern_replace_last("2026-12-23、2027-01-01",'
        r' "([0-9]+)-([0-9]+)-([0-9]+)", "$1年$2月$3日");'
        r' say pattern_replace_last("卵", "牛乳", "たまご");'
        r' say pattern_replace_last("Aurora aurora",'
        r' "aurora", "オーロラ", "i");',
        capsys,
    )

    assert out == (
        "AURORA: 卵、卵、たまご\n"
        "AURORA: 2026-12-23、2027年01月01日\n"
        "AURORA: 卵\n"
        "AURORA: Aurora オーロラ\n"
    )


def test_replace_group_replaces_only_group(capsys):
    out = _run(
        r'say pattern_replace_group("2026-12-23、2027-01-01",'
        r' "([0-9]+)-([0-9]+)-([0-9]+)", 2, "○○");'
        r' say pattern_replace_group("2026-12-23",'
        r' "(?P<year>[0-9]+)-(?P<month>[0-9]+)-(?P<day>[0-9]+)",'
        r' "month", "${year}年");'
        r' say pattern_replace_group("卵12個、牛乳3本",'
        r' "[0-9]+", 0, "○");'
        r' say pattern_replace_group("卵個、卵2個",'
        r' "卵([0-9]+)?個", 1, "○");'
        r' say pattern_replace_group("卵", "([0-9]+)", 1, "○");',
        capsys,
    )

    assert out == (
        "AURORA: 2026-○○-23、2027-○○-01\n"
        "AURORA: 2026-2026年-23\n"
        "AURORA: 卵○個、牛乳○本\n"
        "AURORA: 卵個、卵○個\n"
        "AURORA: 卵\n"
    )


def test_mask_hides_matches(capsys):
    out = _run(
        r'say pattern_mask("電話は090-1234-5678です", "[0-9]");'
        r' say pattern_mask("卵12個", "[0-9]+", "○");'
        r' say pattern_mask("Aurora", "aurora", "#", "i");'
        r' say pattern_mask("卵", "牛乳");'
        r' say pattern_mask("ab", "x*");',
        capsys,
    )

    assert out == (
        "AURORA: 電話は***-****-****です\n"
        "AURORA: 卵○○個\n"
        "AURORA: ######\n"
        "AURORA: 卵\n"
        "AURORA: ab\n"
    )


# 📌 エラー（行番号付き日本語、try / rescue 可）
def test_find_from_position_must_be_in_range():
    for source in (
        r'say pattern_find_from("卵12個", "[0-9]+", -1);',
        r'say pattern_find_from("卵12個", "[0-9]+", 1.5);',
        r'say pattern_find_from("卵12個", "[0-9]+", "1");',
        r'say pattern_find_from("卵12個", "[0-9]+", true);',
    ):
        assert "開始位置は0 以上の整数" in _error(source)
    assert "開始位置は 0 から 4 まで" in _error(
        r'say pattern_find_from("卵12個", "[0-9]+", 5);'
    )


def test_group_must_exist_and_have_valid_shape():
    for source in (
        r'say pattern_group("2026-12", "([0-9]+)-([0-9]+)", 3);',
        r'say pattern_group("2026-12", "([0-9]+)-([0-9]+)", "month");',
        r'say pattern_replace_group("2026-12", "([0-9]+)", 2, "○");',
    ):
        assert "対応するグループがありません" in _error(source)
    for source in (
        r'say pattern_group("2026-12", "([0-9]+)", -1);',
        r'say pattern_group("2026-12", "([0-9]+)", 1.5);',
        r'say pattern_group("2026-12", "([0-9]+)", "");',
        r'say pattern_group("2026-12", "([0-9]+)", true);',
        r'say pattern_group("2026-12", "([0-9]+)", [1]);',
    ):
        assert "グループは 0 以上の整数か名前" in _error(source)


def test_mask_must_be_one_character():
    for source in (
        r'say pattern_mask("卵12個", "[0-9]+", "");',
        r'say pattern_mask("卵12個", "[0-9]+", "○○");',
        r'say pattern_mask("卵12個", "[0-9]+", 1);',
    ):
        assert "伏せる文字は 1 文字" in _error(source)


def test_wrong_types_and_invalid_patterns_are_errors():
    assert "pattern_starts_with に渡せるのは文字列だけ" in _error(
        r'say pattern_starts_with(12, "[0-9]+");'
    )
    assert "pattern_matches_empty のパターンは文字列" in _error(
        r"say pattern_matches_empty(12);"
    )
    assert "パターンが正しくありません" in _error(
        r'say pattern_matches_empty("([0-9]+");'
    )
    assert "置き換える文字列は文字列" in _error(
        r'say pattern_replace_last("卵", "卵", 12);'
    )
    assert "置き換える文字列は文字列" in _error(
        r'say pattern_replace_group("卵2個", "([0-9]+)", 1, 12);'
    )
    assert "対応するグループがありません" in _error(
        r'say pattern_replace_last("卵", "卵", "$1");'
    )


def test_heavy_pattern_still_rejected():
    assert "重すぎる" in _error(
        r'say pattern_starts_with("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaab", "(a+)+");'
    )
    assert "重すぎる" in _error(
        r'say pattern_ends_with("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaab", "(a|aa)+");'
    )
    assert "重すぎる" in _error(
        r'say pattern_mask("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaab", "(a+)+");'
    )


def test_result_limits_are_errors():
    assert "pattern_positions の結果は 100000 件まで" in _error(
        r'say pattern_positions(repeat_text("a", 100000), "x*");'
    )
    assert "pattern_split_keep の結果は 100000 件まで" in _error(
        r'say pattern_split_keep(repeat_text("a", 100000), "x*");'
    )
    assert "pattern_replace_last の結果は 1000000 文字まで" in _error(
        r'say pattern_replace_last(repeat_text("卵", 100000),'
        r' "卵", repeat_text("あ", 1000000));'
    )
    assert "pattern_replace_group の結果は 1000000 文字まで" in _error(
        r'say pattern_replace_group(repeat_text("卵", 100000),'
        r' "(卵)", 1, repeat_text("あ", 1000000));'
    )


def test_errors_are_catchable(capsys):
    out = _run(
        r'try { say pattern_group("2026-12", "([0-9]+)", "month"); }'
        r' rescue problem { say "そのグループはありません"; }',
        capsys,
    )

    assert out == "AURORA: そのグループはありません\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe pattern_mask(text, pattern) { serve "自前"; }'
        r' say pattern_mask("卵12個", "[0-9]+");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 対話モードと CLI
def test_repl_help_mentions_expansion2(capsys):
    lines = iter(
        [
            'pattern_starts_with("卵12個", "卵")',
            'pattern_mask("卵12個", "[0-9]+")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "pattern_starts_with" in out
    assert "pattern_replace_group" in out
    assert "pattern_mask" in out


def test_cli_runs_finding_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/finding.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: そのグループはありません\n" in result.stdout
