"""Phase 39 日付と時刻の拡充 2 のテスト（#39）。

曜日の短縮・平日判定、年内の位置、週・年の初めと終わり、
期間の長さと日本語表記、営業日の加減を、字句解析から
評価まで通して確認する。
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


# 📌 曜日の短縮・平日判定・日付の日本語表記
def test_weekday_short_and_is_weekday(capsys):
    out = _run(
        'say weekday_short("2026-12-21");'
        'say weekday_short("2026-12-23");'
        'say weekday_short("2026-12-27");'
        'say is_weekday("2026-12-25");'
        'say is_weekday("2026-12-26");'
        'say is_weekday("2026-12-27");',
        capsys,
    )

    assert out == (
        "AURORA: 月\n"
        "AURORA: 水\n"
        "AURORA: 日\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


def test_date_text(capsys):
    out = _run(
        'say date_text("2026-12-23");'
        'say date_text("2026-01-05 13:05:09");',
        capsys,
    )

    assert out == (
        "AURORA: 2026年12月23日（水曜日）\n"
        "AURORA: 2026年1月5日（月曜日）\n"
    )


# 📌 年内の位置
def test_day_of_year_week_of_year_quarter(capsys):
    out = _run(
        'say day_of_year("2026-01-01");'
        'say day_of_year("2026-12-23");'
        'say day_of_year("2024-12-31");'
        'say week_of_year("2026-12-23");'
        'say week_of_year("2027-01-01");'
        'say week_of_year("2024-12-31");'
        'say quarter("2026-02-01");'
        'say quarter("2026-04-01");'
        'say quarter("2026-09-30");'
        'say quarter("2026-12-23");',
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: 357\n"
        "AURORA: 366\n"
        "AURORA: 52\n"
        "AURORA: 53\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: 3\n"
        "AURORA: 4\n"
    )


# 📌 週・年の初めと終わり
def test_start_and_end_of_week(capsys):
    out = _run(
        'say start_of_week("2026-12-23");'
        'say end_of_week("2026-12-23");'
        'say start_of_week("2026-12-21");'
        'say end_of_week("2026-12-27");'
        'say start_of_week("2026-12-27 13:05:09");'
        'say end_of_week("2026-12-21 13:05:09");',
        capsys,
    )

    assert out == (
        "AURORA: 2026-12-21\n"
        "AURORA: 2026-12-27\n"
        "AURORA: 2026-12-21\n"
        "AURORA: 2026-12-27\n"
        "AURORA: 2026-12-21 13:05:09\n"
        "AURORA: 2026-12-27 13:05:09\n"
    )


def test_start_and_end_of_year(capsys):
    out = _run(
        'say start_of_year("2026-12-23");'
        'say end_of_year("2026-12-23");'
        'say start_of_year("2026-06-15 13:05:09");'
        'say end_of_year("2026-06-15 13:05:09");',
        capsys,
    )

    assert out == (
        "AURORA: 2026-01-01\n"
        "AURORA: 2026-12-31\n"
        "AURORA: 2026-01-01 13:05:09\n"
        "AURORA: 2026-12-31 13:05:09\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say end_of_week("9999-12-31");',
        'say add_business_days("9999-12-31", 1);',
        'say add_business_days("0001-01-01", -1);',
        'say add_business_days("2026-01-01", 100000000);',
    ],
)
def test_overflow_is_japanese_error(source):
    with pytest.raises(AslRuntimeError, match="日付の範囲を超えました"):
        Evaluator().evaluate(_parse(source))


# 📌 期間の長さ
def test_minutes_and_hours_between(capsys):
    out = _run(
        'say minutes_between("2026-12-23 13:00:00",'
        ' "2026-12-23 14:30:00");'
        'say minutes_between("2026-12-23 13:00:00",'
        ' "2026-12-23 13:00:59");'
        'say minutes_between("2026-12-23 13:01:30",'
        ' "2026-12-23 13:00:00");'
        'say hours_between("2026-12-23 13:00:00",'
        ' "2026-12-24 15:00:00");'
        'say hours_between("2026-12-23", "2026-12-24");',
        capsys,
    )

    assert out == (
        "AURORA: 90\n"
        "AURORA: 0\n"
        "AURORA: -1\n"
        "AURORA: 26\n"
        "AURORA: 24\n"
    )


def test_weeks_between(capsys):
    out = _run(
        'say weeks_between("2026-12-01", "2026-12-23");'
        'say weeks_between("2026-12-01", "2026-12-07");'
        'say weeks_between("2026-12-23", "2026-12-01");'
        'say weeks_between("2026-12-01 23:00:00",'
        ' "2026-12-08 01:00:00");',
        capsys,
    )

    assert out == (
        "AURORA: 3\n" "AURORA: 0\n" "AURORA: -3\n" "AURORA: 1\n"
    )


def test_duration_text(capsys):
    out = _run(
        "say duration_text(0);"
        "say duration_text(45);"
        "say duration_text(600);"
        "say duration_text(3600);"
        "say duration_text(90061);"
        "say duration_text(-3661);"
        "say duration_text(172800);",
        capsys,
    )

    assert out == (
        "AURORA: 0秒\n"
        "AURORA: 45秒\n"
        "AURORA: 10分\n"
        "AURORA: 1時間\n"
        "AURORA: 1日1時間1分1秒\n"
        "AURORA: -1時間1分1秒\n"
        "AURORA: 2日\n"
    )


# 📌 営業日
def test_add_business_days(capsys):
    out = _run(
        'say add_business_days("2026-12-25", 1);'
        'say add_business_days("2026-12-25", 5);'
        'say add_business_days("2026-12-28", -1);'
        'say add_business_days("2026-12-26", 0);'
        'say add_business_days("2026-12-26", 1);'
        'say add_business_days("2026-12-27", -1);'
        'say add_business_days("2026-12-25 13:05:09", 1);',
        capsys,
    )

    assert out == (
        "AURORA: 2026-12-28\n"
        "AURORA: 2027-01-01\n"
        "AURORA: 2026-12-25\n"
        "AURORA: 2026-12-26\n"
        "AURORA: 2026-12-28\n"
        "AURORA: 2026-12-25\n"
        "AURORA: 2026-12-28 13:05:09\n"
    )


def test_business_days_between(capsys):
    out = _run(
        'say business_days_between("2026-12-25", "2026-12-28");'
        'say business_days_between("2026-12-28", "2026-12-25");'
        'say business_days_between("2026-12-23", "2026-12-23");'
        'say business_days_between("2026-12-21", "2026-12-28");'
        'say business_days_between("2026-12-01", "2026-12-31");'
        'say add_business_days("2026-12-01",'
        ' business_days_between("2026-12-01", "2026-12-31"));',
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: -1\n"
        "AURORA: 0\n"
        "AURORA: 5\n"
        "AURORA: 22\n"
        "AURORA: 2026-12-31\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say weekday_short("2026/12/23");',
        "say is_weekday(20261223);",
        'say day_of_year("2026-02-30");',
        'say week_of_year("");',
        'say quarter(true);',
        'say start_of_week("2026-13-01");',
        'say end_of_year(2026);',
        'say minutes_between("2026-12-23", 1);',
        'say hours_between("2026-12-23");',
        'say weeks_between("2026-12-23", "あした");',
        'say duration_text(1.5);',
        'say duration_text("90");',
        'say date_text(20261223);',
        'say add_business_days("2026-12-25", 1.5);',
        'say business_days_between("2026-12-25", true);',
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say end_of_week("9999-12-31");'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe duration_text(seconds) { serve \"自前\"; }"
        "say duration_text(90);",
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_timetable_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "timetable.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: その先は数えられません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_datetime_expansion2(capsys):
    out = _run_repl(
        ':help\nsay add_business_days("2026-12-25", 1);\n:quit\n',
        capsys,
    )

    assert "add_business_days" in out
    assert "AURORA: 2026-12-28\n" in out
