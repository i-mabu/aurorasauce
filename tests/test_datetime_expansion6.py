"""Phase 83 日付と時刻の拡充 6 のテスト（#83）。

同週・同四半期・同年度の判定、半期の初めと終わり、
四半期と年度の日数・残り日数、年・月の営業日と週末の
日数、年内の通日からの日付、秒数からの時刻を、
字句解析から評価まで通して確認する。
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


# 📌 同週・同四半期・同年度の判定（時刻は見ない）
def test_same_week_quarter_fiscal_year(capsys):
    out = _run(
        'say is_same_week("2026-12-21", "2026-12-27 23:59:59");'
        'say is_same_week("2026-12-27", "2026-12-28");'
        'say is_same_quarter("2026-10-01", "2026-12-31");'
        'say is_same_quarter("2026-09-30", "2026-10-01");'
        'say is_same_quarter("2026-12-31", "2027-01-01");'
        'say is_same_fiscal_year("2026-04-01", "2027-03-31");'
        'say is_same_fiscal_year("2026-03-31", "2026-04-01");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 半期の初めと終わり（日時入力は時刻を保つ）
def test_half_year_bounds(capsys):
    out = _run(
        'say start_of_half_year("2026-03-15");'
        'say end_of_half_year("2026-03-15");'
        'say start_of_half_year("2026-12-23 13:05:09");'
        'say end_of_half_year("2026-12-23 13:05:09");',
        capsys,
    )
    assert out == (
        "AURORA: 2026-01-01\n"
        "AURORA: 2026-06-30\n"
        "AURORA: 2026-07-01 13:05:09\n"
        "AURORA: 2026-12-31 13:05:09\n"
    )


# 📌 四半期と年度の日数・残り日数（終わりの日は 0）
def test_quarter_and_fiscal_year_days(capsys):
    out = _run(
        'say days_in_quarter("2026-12-23");'
        'say days_in_quarter("2024-02-29");'
        'say days_remaining_in_quarter("2026-12-23");'
        'say days_remaining_in_quarter("2026-12-31");'
        'say days_remaining_in_fiscal_year("2026-12-23");'
        'say days_remaining_in_fiscal_year("2027-03-31");'
        'say days_remaining_in_fiscal_year("2026-04-01");',
        capsys,
    )
    assert out == (
        "AURORA: 92\n"
        "AURORA: 91\n"
        "AURORA: 8\n"
        "AURORA: 0\n"
        "AURORA: 98\n"
        "AURORA: 0\n"
        "AURORA: 364\n"
    )


# 📌 年・月の営業日と週末の日数（祝日は見ない）
def test_business_and_weekend_days(capsys):
    out = _run(
        "say business_days_in_year(2026);"
        "say business_days_in_year(2024);"
        "say weekend_days_in_month(2026, 12);"
        "say weekend_days_in_month(2024, 2);"
        "say weekend_days_in_year(2026);"
        "say weekend_days_in_year(2024);",
        capsys,
    )
    assert out == (
        "AURORA: 261\n"
        "AURORA: 262\n"
        "AURORA: 8\n"
        "AURORA: 8\n"
        "AURORA: 104\n"
        "AURORA: 104\n"
    )


# 📌 年内の通日からの日付と秒数からの時刻
def test_date_from_day_of_year_and_time_from_seconds(capsys):
    out = _run(
        "say date_from_day_of_year(2026, 1);"
        "say date_from_day_of_year(2024, 60);"
        "say date_from_day_of_year(2026, 365);"
        "say time_from_seconds(0);"
        "say time_from_seconds(47109);"
        "say time_from_seconds(86399);",
        capsys,
    )
    assert out == (
        "AURORA: 2026-01-01\n"
        "AURORA: 2024-02-29\n"
        "AURORA: 2026-12-31\n"
        "AURORA: 00:00:00\n"
        "AURORA: 13:05:09\n"
        "AURORA: 23:59:59\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_same_week("2026-12-23", 1);',
        'say is_same_quarter("2026-13-01", "2026-12-23");',
        'say start_of_half_year("2026/12/23");',
        'say days_remaining_in_fiscal_year("9999-12-31");',
        "say business_days_in_year(0);",
        "say weekend_days_in_month(2026, 13);",
        "say weekend_days_in_year(10000);",
        "say date_from_day_of_year(2026, 0);",
        "say date_from_day_of_year(2026, 366);",
        "say date_from_day_of_year(2024, 367);",
        "say time_from_seconds(-1);",
        "say time_from_seconds(86400);",
        "say time_from_seconds(1.5);",
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe is_same_week(first, second) { serve "同じ週か"; }'
        'say is_same_week("2026-12-23", "2026-12-24");',
        capsys,
    )
    assert out == "AURORA: 同じ週か\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "is_same_week" in out
    assert "time_from_seconds" in out
