"""Phase 72 日付と時刻の拡充 5 のテスト（#72）。

時刻の形の判定と抽出、同月・同年の判定、半期・年度の
初めと終わり、月の曜日と営業日の数、月・年の残り日数、
ISO 週表記を、字句解析から評価まで通して確認する。
"""

import pytest

from asl.evaluator import AslRuntimeError, Evaluator
from asl.lexer import Lexer
from asl.parser import Parser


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


# 📌 時刻の形の判定（時:分、または時:分:秒）
def test_is_valid_time(capsys):
    out = _run(
        'say is_valid_time("00:00");'
        'say is_valid_time("23:59:59");'
        'say is_valid_time("24:00");'
        'say is_valid_time("12:60");'
        'say is_valid_time("12:00:60");'
        'say is_valid_time("9:05");'
        'say is_valid_time("2026-12-23");'
        'say is_valid_time(" 13:05 ");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


# 📌 時刻の抽出（日付だけの入力は 0 時）
def test_time_of_day_and_seconds_since_midnight(capsys):
    out = _run(
        'say time_of_day("2026-12-23 13:05:09");'
        'say time_of_day("2026-12-23");'
        'say seconds_since_midnight("2026-12-23 13:05:09");'
        'say seconds_since_midnight("2026-12-23 00:00:00");'
        'say seconds_since_midnight("2026-12-23 23:59:59");',
        capsys,
    )
    assert out == (
        "AURORA: 13:05:09\n"
        "AURORA: 00:00:00\n"
        "AURORA: 47109\n"
        "AURORA: 0\n"
        "AURORA: 86399\n"
    )


# 📌 同月・同年の判定と半期
def test_same_month_year_and_half_year(capsys):
    out = _run(
        'say is_same_month("2026-12-01", "2026-12-31 23:59:59");'
        'say is_same_month("2026-12-31", "2027-01-01");'
        'say is_same_year("2026-01-01", "2026-12-31");'
        'say is_same_year("2026-12-31", "2027-01-01");'
        'say half_year("2026-06-30");'
        'say half_year("2026-07-01");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
    )


# 📌 年度の初めと終わり（4 月始まり）
def test_fiscal_year_bounds(capsys):
    out = _run(
        'say start_of_fiscal_year("2026-12-23");'
        'say end_of_fiscal_year("2026-12-23");'
        'say start_of_fiscal_year("2027-02-01");'
        'say end_of_fiscal_year("2027-02-01");'
        'say start_of_fiscal_year("2026-04-01 09:00:00");'
        'say end_of_fiscal_year("2026-03-31 09:00:00");',
        capsys,
    )
    assert out == (
        "AURORA: 2026-04-01\n"
        "AURORA: 2027-03-31\n"
        "AURORA: 2026-04-01\n"
        "AURORA: 2027-03-31\n"
        "AURORA: 2026-04-01 09:00:00\n"
        "AURORA: 2026-03-31 09:00:00\n"
    )


# 📌 月の曜日と営業日の数
def test_weekday_and_business_days_in_month(capsys):
    out = _run(
        "say weekday_count_in_month(2026, 12, 3);"
        "say weekday_count_in_month(2026, 12, 1);"
        "say weekday_count_in_month(2027, 2, 7);"
        "say business_days_in_month(2026, 12);"
        "say business_days_in_month(2027, 2);",
        capsys,
    )
    assert out == (
        "AURORA: 5\n"
        "AURORA: 4\n"
        "AURORA: 4\n"
        "AURORA: 23\n"
        "AURORA: 20\n"
    )


# 📌 月・年の残り日数（その日自身は数えない）
def test_days_remaining(capsys):
    out = _run(
        'say days_remaining_in_month("2026-12-23");'
        'say days_remaining_in_month("2026-12-31");'
        'say days_remaining_in_month("2024-02-01");'
        'say days_remaining_in_year("2026-12-23");'
        'say days_remaining_in_year("2026-12-31");'
        'say days_remaining_in_year("2024-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 8\n"
        "AURORA: 0\n"
        "AURORA: 28\n"
        "AURORA: 8\n"
        "AURORA: 0\n"
        "AURORA: 365\n"
    )


# 📌 ISO 週表記（年の境目では ISO の年がずれる）
def test_iso_week_text(capsys):
    out = _run(
        'say iso_week_text("2026-12-23");'
        'say iso_week_text("2027-01-01");'
        'say iso_week_text("2019-12-30");'
        'say iso_week_text("2026-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 2026-W52-3\n"
        "AURORA: 2026-W53-5\n"
        "AURORA: 2020-W01-1\n"
        "AURORA: 2026-W01-4\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        "say is_valid_time(1305);",
        'say time_of_day("13:05");',
        'say is_same_month("2026-12-23", 1);',
        'say half_year("2026-13-01");',
        "say weekday_count_in_month(2026, 12, 0);",
        "say weekday_count_in_month(2026, 12, 8);",
        "say weekday_count_in_month(2026, 13, 1);",
        "say business_days_in_month(0, 12);",
        'say iso_week_text("2026/12/23");',
        'say start_of_fiscal_year("0001-01-01");',
        'say end_of_fiscal_year("9999-12-31");',
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe half_year(day) { serve "上半期か下半期か"; }'
        'say half_year("2026-12-23");',
        capsys,
    )
    assert out == "AURORA: 上半期か下半期か\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "is_valid_time" in out
    assert "iso_week_text" in out
