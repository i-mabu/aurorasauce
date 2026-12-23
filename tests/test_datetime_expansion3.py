"""Phase 50 日付と時刻の拡充 3 のテスト（#50）。

形の判定、前後と同日の判定、範囲の判定と寄せ、日付の並び、
第何曜日・四半期の初めと終わり、満年齢を、字句解析から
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


# 📌 形の判定
def test_is_valid_date_and_datetime(capsys):
    out = _run(
        'say is_valid_date("2026-12-23");'
        'say is_valid_date("2024-02-29");'
        'say is_valid_date("2026-02-29");'
        'say is_valid_date("2026-12-23 13:05:09");'
        'say is_valid_date("2026/12/23");'
        'say is_valid_date("");'
        'say is_valid_date(" 2026-12-23 ");'
        'say is_valid_datetime("2026-12-23 13:05:09");'
        'say is_valid_datetime("2026-12-23T13:05:09");'
        'say is_valid_datetime("2026-12-23");'
        'say is_valid_datetime("2026-12-23 24:00:00");'
        'say is_valid_datetime("2026-02-30 13:05:09");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 前後と同日の判定
def test_is_before_after_same_day(capsys):
    out = _run(
        'say is_before("2026-12-23", "2026-12-24");'
        'say is_before("2026-12-23", "2026-12-23");'
        'say is_before("2026-12-23 13:00:00", "2026-12-23");'
        'say is_after("2026-12-24", "2026-12-23");'
        'say is_after("2026-12-23", "2026-12-23 00:00:00");'
        'say is_same_day("2026-12-23", "2026-12-23 23:59:59");'
        'say is_same_day("2026-12-23", "2026-12-24");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 範囲の判定と寄せ
def test_is_between_dates_and_clamp_date(capsys):
    out = _run(
        'say is_between_dates("2026-12-23", "2026-12-01",'
        ' "2026-12-31");'
        'say is_between_dates("2026-12-01", "2026-12-01",'
        ' "2026-12-31");'
        'say is_between_dates("2026-12-31 23:59:59",'
        ' "2026-12-01", "2026-12-31");'
        'say is_between_dates("2027-01-01", "2026-12-01",'
        ' "2026-12-31");'
        'say clamp_date("2026-12-23", "2026-12-01",'
        ' "2026-12-31");'
        'say clamp_date("2026-11-30", "2026-12-01",'
        ' "2026-12-31");'
        'say clamp_date("2027-01-05 13:05:09", "2026-12-01",'
        ' "2026-12-31");'
        'say clamp_date("2026-11-30",'
        ' "2026-12-01 09:00:00", "2026-12-31");'
        'say clamp_date("2026-12-23 13:05:09", "2026-12-01",'
        ' "2026-12-31");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: 2026-12-23\n"
        "AURORA: 2026-12-01\n"
        "AURORA: 2026-12-31\n"
        "AURORA: 2026-12-01 09:00:00\n"
        "AURORA: 2026-12-23 13:05:09\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say is_between_dates("2026-12-23", "2026-12-31",'
        ' "2026-12-01");',
        'say clamp_date("2026-12-23", "2026-12-31",'
        ' "2026-12-01");',
    ],
)
def test_reversed_bounds_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="下限は上限以下"):
        Evaluator().evaluate(_parse(source))


# 📌 日付の並び
def test_date_range(capsys):
    out = _run(
        'say date_range("2026-12-23", "2026-12-25");'
        'say date_range("2026-12-23", "2026-12-23");'
        'say date_range("2026-12-25", "2026-12-23");'
        'say date_range("2026-12-30 23:00:00",'
        ' "2027-01-01 01:00:00");'
        'say count(date_range("2024-01-01", "2024-12-31"));',
        capsys,
    )

    assert out == (
        'AURORA: ["2026-12-23", "2026-12-24", "2026-12-25"]\n'
        'AURORA: ["2026-12-23"]\n'
        "AURORA: []\n"
        'AURORA: ["2026-12-30", "2026-12-31", "2027-01-01"]\n'
        "AURORA: 366\n"
    )


def test_date_range_limit_is_japanese_error():
    with pytest.raises(AslRuntimeError, match="1000000 個まで"):
        Evaluator().evaluate(
            _parse('say date_range("0001-01-01", "9999-12-31");')
        )


# 📌 第何曜日
def test_nth_weekday_of_month(capsys):
    out = _run(
        "say nth_weekday_of_month(2026, 12, 3, 4);"
        "say nth_weekday_of_month(2026, 12, 3, 1);"
        "say nth_weekday_of_month(2026, 12, 5, -1);"
        "say nth_weekday_of_month(2026, 12, 5, -2);"
        "say nth_weekday_of_month(2026, 8, 1, 5);"
        "say nth_weekday_of_month(2024, 2, 4, -1);",
        capsys,
    )

    assert out == (
        "AURORA: 2026-12-23\n"
        "AURORA: 2026-12-02\n"
        "AURORA: 2026-12-25\n"
        "AURORA: 2026-12-18\n"
        "AURORA: 2026-08-31\n"
        "AURORA: 2024-02-29\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say nth_weekday_of_month(2026, 2, 1, 5);",
        "say nth_weekday_of_month(2026, 12, 0, 1);",
        "say nth_weekday_of_month(2026, 12, 8, 1);",
        "say nth_weekday_of_month(2026, 12, 3, 0);",
        "say nth_weekday_of_month(2026, 12, 3, 6);",
        "say nth_weekday_of_month(2026, 12, 3, -6);",
        "say nth_weekday_of_month(2026, 13, 3, 1);",
        "say nth_weekday_of_month(0, 12, 3, 1);",
        "say nth_weekday_of_month(2026.5, 12, 3, 1);",
    ],
)
def test_nth_weekday_bad_arguments(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


# 📌 四半期の初めと終わり
def test_start_and_end_of_quarter(capsys):
    out = _run(
        'say start_of_quarter("2026-02-15");'
        'say end_of_quarter("2026-02-15");'
        'say start_of_quarter("2026-12-23");'
        'say end_of_quarter("2026-12-23");'
        'say start_of_quarter("2026-05-31 13:05:09");'
        'say end_of_quarter("2026-08-01 13:05:09");',
        capsys,
    )

    assert out == (
        "AURORA: 2026-01-01\n"
        "AURORA: 2026-03-31\n"
        "AURORA: 2026-10-01\n"
        "AURORA: 2026-12-31\n"
        "AURORA: 2026-04-01 13:05:09\n"
        "AURORA: 2026-09-30 13:05:09\n"
    )


# 📌 満年齢
def test_age_on(capsys):
    out = _run(
        'say age_on("2000-12-23", "2026-12-23");'
        'say age_on("2000-12-24", "2026-12-23");'
        'say age_on("2026-12-23", "2026-12-23");'
        'say age_on("2000-02-29", "2026-02-28");'
        'say age_on("2000-02-29", "2026-03-01");'
        'say age_on("2000-02-29", "2028-02-29");'
        'say age_on("2000-12-23 23:00:00", "2026-12-23");',
        capsys,
    )

    assert out == (
        "AURORA: 26\n"
        "AURORA: 25\n"
        "AURORA: 0\n"
        "AURORA: 25\n"
        "AURORA: 26\n"
        "AURORA: 28\n"
        "AURORA: 26\n"
    )


def test_age_on_before_birth_is_japanese_error():
    with pytest.raises(AslRuntimeError, match="誕生日以降"):
        Evaluator().evaluate(
            _parse('say age_on("2026-12-24", "2026-12-23");')
        )


@pytest.mark.parametrize(
    "source",
    [
        "say is_valid_date(20261223);",
        "say is_valid_datetime(true);",
        'say is_before("2026/12/23", "2026-12-24");',
        'say is_after("2026-12-23", 1);',
        'say is_same_day("2026-12-23");',
        'say is_between_dates("2026-12-23", "2026-12-01");',
        'say clamp_date("2026-02-30", "2026-12-01",'
        ' "2026-12-31");',
        'say date_range("2026-12-23", "あした");',
        'say start_of_quarter("2026-13-01");',
        "say end_of_quarter(2026);",
        'say age_on("2000-12-23", true);',
    ],
)
def test_bad_arguments_are_japanese_errors(source):
    with pytest.raises(AslRuntimeError, match="line 1:"):
        Evaluator().evaluate(_parse(source))


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try {"
        "  say nth_weekday_of_month(2026, 2, 1, 5);"
        "} rescue problem {"
        '  say "受け止めた";'
        "}",
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe age_on(birth, on) { serve "自前"; }'
        'say age_on("2000-12-23", "2026-12-23");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_cli_runs_almanac_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "almanac.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: その曜日はありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_datetime_expansion3(capsys):
    out = _run_repl(
        ':help\nsay age_on("2000-12-23", "2026-12-23");\n:quit\n',
        capsys,
    )

    assert "age_on" in out
    assert "AURORA: 26\n" in out
