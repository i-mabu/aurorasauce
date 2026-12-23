"""Phase 61 日付と時刻の拡充 4 のテスト（#61）。

月カレンダー・年の日数・前後の曜日、年度と年度の四半期、
元号・干支・星座・季節の表示、相対的な日の言い方、期間の
重なりと月の並びを、字句解析から評価まで通して確認する。
"""

import subprocess
import sys
from pathlib import Path

import pytest

from asl.evaluator import AslRuntimeError, Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 月カレンダーと年の日数
def test_month_calendar_and_days_in_year(capsys):
    out = _run(
        "say month_calendar(2026, 12);"
        "say month_calendar(2027, 2);"
        'say days_in_year("2024-02-29");'
        'say days_in_year("2026-12-23");'
        'say days_in_year("1900-06-01");'
        'say days_in_year("2000-06-01");',
        capsys,
    )

    assert out == (
        "AURORA: [[0, 1, 2, 3, 4, 5, 6], "
        "[7, 8, 9, 10, 11, 12, 13], "
        "[14, 15, 16, 17, 18, 19, 20], "
        "[21, 22, 23, 24, 25, 26, 27], "
        "[28, 29, 30, 31, 0, 0, 0]]\n"
        "AURORA: [[1, 2, 3, 4, 5, 6, 7], "
        "[8, 9, 10, 11, 12, 13, 14], "
        "[15, 16, 17, 18, 19, 20, 21], "
        "[22, 23, 24, 25, 26, 27, 28]]\n"
        "AURORA: 366\n"
        "AURORA: 365\n"
        "AURORA: 365\n"
        "AURORA: 366\n"
    )


# 📌 前後の曜日（その日自身は含めない）
def test_next_and_prev_weekday(capsys):
    out = _run(
        'say next_weekday("2026-12-23", 1);'
        'say next_weekday("2026-12-23", 3);'
        'say prev_weekday("2026-12-23", 5);'
        'say prev_weekday("2026-12-23", 3);'
        'say next_weekday("2026-12-23 13:05:09", 7);',
        capsys,
    )

    assert out == (
        "AURORA: 2026-12-28\n"
        "AURORA: 2026-12-30\n"
        "AURORA: 2026-12-18\n"
        "AURORA: 2026-12-16\n"
        "AURORA: 2026-12-27 13:05:09\n"
    )


# 📌 年度と年度の四半期（4 月始まり）
def test_fiscal_year_and_quarter(capsys):
    out = _run(
        'say fiscal_year("2026-04-01");'
        'say fiscal_year("2027-03-31");'
        'say fiscal_year("2026-03-31");'
        'say fiscal_quarter("2026-04-01");'
        'say fiscal_quarter("2026-07-01");'
        'say fiscal_quarter("2026-10-01");'
        'say fiscal_quarter("2027-01-01");',
        capsys,
    )

    assert out == (
        "AURORA: 2026\n"
        "AURORA: 2026\n"
        "AURORA: 2025\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: 3\n"
        "AURORA: 4\n"
    )


# 📌 元号（改元の日で切り替え、1 年目は元年）
def test_japanese_era(capsys):
    out = _run(
        'say japanese_era("1868-09-08");'
        'say japanese_era("1912-07-29");'
        'say japanese_era("1912-07-30");'
        'say japanese_era("1926-12-25");'
        'say japanese_era("1989-01-07");'
        'say japanese_era("1989-01-08");'
        'say japanese_era("2019-04-30");'
        'say japanese_era("2019-05-01");'
        'say japanese_era("2026-12-23");',
        capsys,
    )

    assert out == (
        "AURORA: 明治元年\n"
        "AURORA: 明治45年\n"
        "AURORA: 大正元年\n"
        "AURORA: 昭和元年\n"
        "AURORA: 昭和64年\n"
        "AURORA: 平成元年\n"
        "AURORA: 平成31年\n"
        "AURORA: 令和元年\n"
        "AURORA: 令和8年\n"
    )


def test_japanese_era_before_meiji_is_japanese_error():
    with pytest.raises(AslRuntimeError, match="明治"):
        Evaluator().evaluate(
            _parse('say japanese_era("1868-09-07");')
        )


# 📌 干支・星座・季節
def test_eto_zodiac_sign_and_season(capsys):
    out = _run(
        'say eto("2024-06-01");'
        'say eto("2026-12-23");'
        'say eto("1984-06-01");'
        'say zodiac_sign("2026-01-19");'
        'say zodiac_sign("2026-01-20");'
        'say zodiac_sign("2026-12-21");'
        'say zodiac_sign("2026-12-22");'
        'say season("2026-03-01");'
        'say season("2026-06-01");'
        'say season("2026-09-01");'
        'say season("2026-12-01");'
        'say season("2026-02-28");',
        capsys,
    )

    assert out == (
        "AURORA: 甲辰\n"
        "AURORA: 丙午\n"
        "AURORA: 甲子\n"
        "AURORA: 山羊座\n"
        "AURORA: 水瓶座\n"
        "AURORA: 射手座\n"
        "AURORA: 山羊座\n"
        "AURORA: 春\n"
        "AURORA: 夏\n"
        "AURORA: 秋\n"
        "AURORA: 冬\n"
        "AURORA: 冬\n"
    )


# 📌 相対的な日の言い方
def test_relative_day_text(capsys):
    out = _run(
        'say relative_day_text("2026-12-23", "2026-12-23");'
        'say relative_day_text("2026-12-24", "2026-12-23");'
        'say relative_day_text("2026-12-25", "2026-12-23");'
        'say relative_day_text("2026-12-22", "2026-12-23");'
        'say relative_day_text("2026-12-21", "2026-12-23");'
        'say relative_day_text("2027-01-02", "2026-12-23");'
        'say relative_day_text("2026-12-13", "2026-12-23");',
        capsys,
    )

    assert out == (
        "AURORA: 今日\n"
        "AURORA: 明日\n"
        "AURORA: 明後日\n"
        "AURORA: 昨日\n"
        "AURORA: 一昨日\n"
        "AURORA: 10日後\n"
        "AURORA: 10日前\n"
    )


# 📌 期間の重なり（両端を含む、重ならなければ 0）
def test_overlap_days(capsys):
    out = _run(
        'say overlap_days("2026-12-20", "2026-12-25",'
        ' "2026-12-23", "2026-12-31");'
        'say overlap_days("2026-12-01", "2026-12-31",'
        ' "2026-12-10", "2026-12-12");'
        'say overlap_days("2026-12-01", "2026-12-10",'
        ' "2026-12-11", "2026-12-20");'
        'say overlap_days("2026-12-23", "2026-12-23",'
        ' "2026-12-23", "2026-12-23");',
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
    )


def test_overlap_days_reversed_is_japanese_error():
    with pytest.raises(AslRuntimeError, match="開始は終了以下"):
        Evaluator().evaluate(
            _parse(
                'say overlap_days("2026-12-25", "2026-12-20",'
                ' "2026-12-23", "2026-12-31");'
            )
        )


# 📌 月の並び（両端の月を含む、逆向きは空）
def test_month_range(capsys):
    out = _run(
        'say month_range("2026-11-15", "2027-02-01");'
        'say month_range("2026-12-01", "2026-12-31");'
        'say month_range("2027-02-01", "2026-11-15");',
        capsys,
    )

    assert out == (
        'AURORA: ["2026-11", "2026-12", "2027-01", "2027-02"]\n'
        'AURORA: ["2026-12"]\n'
        "AURORA: []\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        "say month_calendar(2026, 13);",
        'say month_calendar("2026", 12);',
        "say days_in_year(2026);",
        'say next_weekday("2026-12-23", 0);',
        'say prev_weekday("2026-12-23", 8);',
        'say fiscal_year("2026/12/23");',
        "say japanese_era(true);",
        'say eto("2026-02-30");',
        "say zodiac_sign(20261223);",
        'say season("あした");',
        'say relative_day_text("2026-12-23", 1);',
        'say overlap_days("2026-12-01", "2026-12-31",'
        ' "2026-12-10");',
        'say month_range("2026-13-01", "2027-02-01");',
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say japanese_era("1868-09-07");'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe season(day) { serve "自前"; }'
        'say season("2026-12-23");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_datetime_expansion4(capsys):
    out = _run_repl(":help\n:quit\n", capsys)

    assert "month_calendar" in out
    assert "japanese_era" in out
    assert "month_range" in out


def test_cli_runs_seasons_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "seasons.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 令和8年\n" in result.stdout
