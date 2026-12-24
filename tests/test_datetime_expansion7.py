"""Phase 94 日付と時刻の拡充 7 のテスト（#94）。

同半期・同年度の四半期・月初めと月終わりの判定、
四半期の加減と差、半期・年度の日数と半期の残り日数、
四半期の営業日と週末の日数、年の曜日の数、
ISO 週からの日付を、字句解析から評価まで通して確認する。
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


# 📌 同半期・同年度の四半期の判定（時刻は見ない）
def test_same_half_year_and_fiscal_quarter(capsys):
    out = _run(
        'say is_same_half_year("2026-01-01", "2026-06-30 23:59:59");'
        'say is_same_half_year("2026-06-30", "2026-07-01");'
        'say is_same_half_year("2026-12-31", "2027-01-01");'
        'say is_same_fiscal_quarter("2026-04-01", "2026-06-30");'
        'say is_same_fiscal_quarter("2026-06-30", "2026-07-01");'
        'say is_same_fiscal_quarter("2027-01-01", "2027-03-31");'
        'say is_same_fiscal_quarter("2026-01-01", "2027-01-01");',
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


# 📌 月初め・月終わりの判定（時刻は見ない）
def test_first_and_last_day_of_month(capsys):
    out = _run(
        'say is_first_day_of_month("2026-12-01 13:05:09");'
        'say is_first_day_of_month("2026-12-02");'
        'say is_last_day_of_month("2024-02-29");'
        'say is_last_day_of_month("2026-02-28");'
        'say is_last_day_of_month("2026-04-30");'
        'say is_last_day_of_month("2026-04-29");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 四半期の加減（月末へ寄せ、日時入力は時刻を保つ）と差
def test_add_and_count_quarters(capsys):
    out = _run(
        'say add_quarters("2026-01-31", 1);'
        'say add_quarters("2026-08-31", 1);'
        'say add_quarters("2026-12-23 13:05:09", -2);'
        'say add_quarters("2026-12-23", 0);'
        'say quarters_between("2026-01-31", "2026-04-30");'
        'say quarters_between("2026-01-31", "2026-04-29");'
        'say quarters_between("2026-10-31", "2026-01-31");'
        'say quarters_between("2026-01-01", "2027-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 2026-04-30\n"
        "AURORA: 2026-11-30\n"
        "AURORA: 2026-06-23 13:05:09\n"
        "AURORA: 2026-12-23\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: -3\n"
        "AURORA: 4\n"
    )


# 📌 半期・年度の日数と半期の残り日数（終わりの日は 0）
def test_half_and_fiscal_year_days(capsys):
    out = _run(
        'say days_in_half_year("2026-03-15");'
        'say days_in_half_year("2024-02-29");'
        'say days_in_half_year("2026-12-23");'
        'say days_remaining_in_half_year("2026-06-30");'
        'say days_remaining_in_half_year("2026-12-23");'
        'say days_in_fiscal_year("2026-04-01");'
        'say days_in_fiscal_year("2023-04-01");'
        'say days_in_fiscal_year("2024-03-31");'
        'say days_in_fiscal_year("9999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 181\n"
        "AURORA: 182\n"
        "AURORA: 184\n"
        "AURORA: 0\n"
        "AURORA: 8\n"
        "AURORA: 365\n"
        "AURORA: 366\n"
        "AURORA: 366\n"
        "AURORA: 366\n"
    )


# 📌 四半期の営業日と週末の日数（祝日は見ない）
def test_quarter_business_and_weekend_days(capsys):
    out = _run(
        'say business_days_in_quarter("2026-12-23");'
        'say weekend_days_in_quarter("2026-12-23");'
        'say business_days_in_quarter("2024-02-29");'
        'say weekend_days_in_quarter("2024-02-29");',
        capsys,
    )
    assert out == (
        "AURORA: 66\n"
        "AURORA: 26\n"
        "AURORA: 65\n"
        "AURORA: 26\n"
    )


# 📌 年の曜日の数と ISO 週からの日付
def test_weekday_count_in_year_and_date_from_iso_week(capsys):
    out = _run(
        "say weekday_count_in_year(2026, 4);"
        "say weekday_count_in_year(2026, 1);"
        "say weekday_count_in_year(2024, 1);"
        "say weekday_count_in_year(2024, 3);"
        "say date_from_iso_week(2026, 1, 1);"
        "say date_from_iso_week(2020, 53, 7);"
        'say iso_week_text(date_from_iso_week(2026, 53, 1));',
        capsys,
    )
    assert out == (
        "AURORA: 53\n"
        "AURORA: 52\n"
        "AURORA: 53\n"
        "AURORA: 52\n"
        "AURORA: 2025-12-29\n"
        "AURORA: 2021-01-03\n"
        "AURORA: 2026-W53-1\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_same_half_year("2026-12-23", 1);',
        'say is_same_fiscal_quarter("2026-13-01", "2026-12-23");',
        'say is_first_day_of_month("2026/12/01");',
        'say add_quarters("2026-12-23", 1.5);',
        'say add_quarters("9999-12-31", 1);',
        'say add_quarters("0001-01-01", -1);',
        'say quarters_between("2026-12-23", "あした");',
        'say days_in_half_year(2026);',
        "say weekday_count_in_year(0, 1);",
        "say weekday_count_in_year(2026, 0);",
        "say weekday_count_in_year(2026, 8);",
        "say date_from_iso_week(0, 1, 1);",
        "say date_from_iso_week(2026, 0, 1);",
        "say date_from_iso_week(2026, 54, 1);",
        "say date_from_iso_week(2025, 53, 1);",
        "say date_from_iso_week(2026, 1, 8);",
        "say date_from_iso_week(9999, 52, 7);",
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe add_quarters(day, amount) { serve "四半期後"; }'
        'say add_quarters("2026-12-23", 1);',
        capsys,
    )
    assert out == "AURORA: 四半期後\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "is_same_half_year" in out
    assert "date_from_iso_week" in out
