"""Phase 31 日時の拡充のテスト（#31）。

週・月・年の加減、月・年の差、曜日番号・週末・うるう年・
月の日数、月の初めと終わりを、字句解析から評価まで通して
確認する。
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


# 📌 週・月・年の加減
def test_add_weeks(capsys):
    out = _run(
        'say add_weeks("2026-12-23", 2);'
        'say add_weeks("2026-12-23", -1);'
        'say add_weeks("2026-12-23 13:05:09", 1);',
        capsys,
    )

    assert out == (
        "AURORA: 2027-01-06\n"
        "AURORA: 2026-12-16\n"
        "AURORA: 2026-12-30 13:05:09\n"
    )


def test_add_months_clamps_to_month_end(capsys):
    out = _run(
        'say add_months("2026-01-31", 1);'
        'say add_months("2024-01-31", 1);'
        'say add_months("2026-03-31", -1);'
        'say add_months("2026-12-23 13:05:09", -13);'
        'say add_months("2026-01-15", 0);',
        capsys,
    )

    assert out == (
        "AURORA: 2026-02-28\n"
        "AURORA: 2024-02-29\n"
        "AURORA: 2026-02-28\n"
        "AURORA: 2025-11-23 13:05:09\n"
        "AURORA: 2026-01-15\n"
    )


def test_add_years_clamps_leap_day(capsys):
    out = _run(
        'say add_years("2024-02-29", 1);'
        'say add_years("2024-02-29", 4);'
        'say add_years("2026-12-23", -26);',
        capsys,
    )

    assert out == (
        "AURORA: 2025-02-28\n"
        "AURORA: 2028-02-29\n"
        "AURORA: 2000-12-23\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say add_weeks("9999-12-31", 1);',
        'say add_weeks("0001-01-01", -1);',
        'say add_months("9999-12-01", 1);',
        'say add_months("0001-01-01", -1);',
        'say add_years("9999-01-01", 1);',
        'say add_months("2026-01-01", 100000000);',
        'say add_years("2026-01-01", 100000000);',
    ],
)
def test_add_overflow_is_japanese_error(source):
    with pytest.raises(AslRuntimeError, match="日付の範囲を超えました"):
        Evaluator().evaluate(_parse(source))


@pytest.mark.parametrize(
    "source",
    [
        'say add_months("2026-01-01", 1.5);',
        'say add_months("2026-01-01", "1");',
        'say add_months(20260101, 1);',
        'say add_months("2026/01/01", 1);',
        'say add_years("2026-02-30", 1);',
    ],
)
def test_add_rejects_bad_arguments(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


# 📌 月・年の差
def test_months_between_counts_complete_months(capsys):
    out = _run(
        'say months_between("2026-01-31", "2026-02-28");'
        'say months_between("2026-01-31", "2026-02-27");'
        'say months_between("2026-01-15", "2027-03-14");'
        'say months_between("2026-01-15", "2027-03-15");'
        'say months_between("2027-01-01", "2026-01-01");'
        'say months_between("2026-12-23", "2026-12-23");',
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 13\n"
        "AURORA: 14\n"
        "AURORA: -12\n"
        "AURORA: 0\n"
    )


def test_months_between_ignores_time(capsys):
    out = _run(
        'say months_between("2026-01-15 23:00:00",'
        ' "2026-02-15 01:00:00");',
        capsys,
    )

    assert out == "AURORA: 1\n"


def test_years_between_counts_complete_years(capsys):
    out = _run(
        'say years_between("2024-02-29", "2025-02-28");'
        'say years_between("2024-02-29", "2025-02-27");'
        'say years_between("2026-12-23", "2028-12-22");'
        'say years_between("2028-12-23", "2026-12-23");',
        capsys,
    )

    assert out == (
        "AURORA: 1\n" "AURORA: 0\n" "AURORA: 1\n" "AURORA: -2\n"
    )


# 📌 曜日番号・週末・うるう年・月の日数
def test_weekday_number_and_weekend(capsys):
    out = _run(
        'say weekday_number("2026-12-21");'
        'say weekday_number("2026-12-23");'
        'say weekday_number("2026-12-27");'
        'say is_weekend("2026-12-25");'
        'say is_weekend("2026-12-26");'
        'say is_weekend("2026-12-27");',
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: 3\n"
        "AURORA: 7\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
    )


def test_leap_year_and_days_in_month(capsys):
    out = _run(
        'say is_leap_year("2024-06-01");'
        'say is_leap_year("2026-06-01");'
        'say is_leap_year("1900-06-01");'
        'say is_leap_year("2000-06-01");'
        'say days_in_month("2024-02-01");'
        'say days_in_month("2026-02-01");'
        'say days_in_month("2026-04-01");'
        'say days_in_month("2026-12-01");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: 29\n"
        "AURORA: 28\n"
        "AURORA: 30\n"
        "AURORA: 31\n"
    )


# 📌 月の初めと終わり
def test_start_and_end_of_month(capsys):
    out = _run(
        'say start_of_month("2026-12-23");'
        'say end_of_month("2026-12-23");'
        'say end_of_month("2024-02-10");'
        'say start_of_month("2026-12-23 13:05:09");'
        'say end_of_month("2026-02-10 13:05:09");',
        capsys,
    )

    assert out == (
        "AURORA: 2026-12-01\n"
        "AURORA: 2026-12-31\n"
        "AURORA: 2024-02-29\n"
        "AURORA: 2026-12-01 13:05:09\n"
        "AURORA: 2026-02-28 13:05:09\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say weekday_number("2026/12/23");',
        "say is_weekend(20261226);",
        'say is_leap_year("2026-13-01");',
        'say days_in_month("2026-02-30");',
        'say start_of_month(true);',
        'say end_of_month("");',
        'say months_between("2026-01-01", 1);',
        'say years_between("2026-01-01");',
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        '  say add_years("9999-01-01", 1);'
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe add_months(value, amount) { serve \"自前\"; }"
        'say add_months("2026-01-31", 1);',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_monthly_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "monthly.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: その先は数えられません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_datetime_expansion(capsys):
    out = _run_repl(
        ':help\nsay add_months("2026-01-31", 1);\n:quit\n',
        capsys,
    )

    assert "add_months" in out
    assert "AURORA: 2026-02-28\n" in out
