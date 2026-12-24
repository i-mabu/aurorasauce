"""Phase 105 日付と時刻の拡充 8 のテスト（#105）。

年の初めと終わり・同じ時刻の判定、半期の加減と差・
週の残り日数、半期と年度の営業日と週末の日数・
四半期の曜日の数、年度の四半期の初めと終わりを、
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


# 📌 年の初め・終わりと、同じ時刻の判定
def test_first_last_day_of_year_and_same_time(capsys):
    out = _run(
        'say is_first_day_of_year("2026-01-01 13:05:09");'
        'say is_first_day_of_year("2026-01-02");'
        'say is_last_day_of_year("2026-12-31");'
        'say is_last_day_of_year("2026-12-30");'
        'say is_same_time("2026-12-23 13:05:09",'
        ' "2027-01-01 13:05:09");'
        'say is_same_time("2026-12-23",'
        ' "2026-12-24 00:00:00");'
        'say is_same_time("2026-12-23 13:05:09",'
        ' "2026-12-23 13:05:10");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 半期の加減（月末へ寄せ、日時入力は時刻を保つ）と差
def test_add_and_count_half_years(capsys):
    out = _run(
        'say add_half_years("2026-01-31", 1);'
        'say add_half_years("2026-08-31", 1);'
        'say add_half_years("2026-12-23 13:05:09", -2);'
        'say add_half_years("2026-12-23", 0);'
        'say half_years_between("2026-01-31", "2026-07-31");'
        'say half_years_between("2026-01-31", "2026-07-30");'
        'say half_years_between("2027-01-31", "2026-01-31");'
        'say half_years_between("2026-01-01", "2028-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 2026-07-31\n"
        "AURORA: 2027-02-28\n"
        "AURORA: 2025-12-23 13:05:09\n"
        "AURORA: 2026-12-23\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: -2\n"
        "AURORA: 4\n"
    )


# 📌 週の残り日数（その日自身は数えず、日曜は 0）
def test_days_remaining_in_week(capsys):
    out = _run(
        'say days_remaining_in_week("2026-12-21");'
        'say days_remaining_in_week("2026-12-24 13:05:09");'
        'say days_remaining_in_week("2026-12-27");',
        capsys,
    )
    assert out == "AURORA: 6\nAURORA: 3\nAURORA: 0\n"


# 📌 半期・年度の営業日と週末の日数（祝日は見ない）
def test_half_and_fiscal_year_business_and_weekend_days(capsys):
    out = _run(
        'say business_days_in_half_year("2026-12-23");'
        'say weekend_days_in_half_year("2026-12-23");'
        'say business_days_in_half_year("2024-02-29");'
        'say weekend_days_in_half_year("2024-02-29");'
        'say business_days_in_fiscal_year("2026-12-23");'
        'say weekend_days_in_fiscal_year("2026-12-23");'
        'say business_days_in_fiscal_year("2023-04-01");'
        'say weekend_days_in_fiscal_year("2024-03-31");'
        'say business_days_in_fiscal_year("9999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 132\n"
        "AURORA: 52\n"
        "AURORA: 130\n"
        "AURORA: 52\n"
        "AURORA: 261\n"
        "AURORA: 104\n"
        "AURORA: 260\n"
        "AURORA: 106\n"
        "AURORA: 262\n"
    )


# 📌 四半期の曜日の数
def test_weekday_count_in_quarter(capsys):
    out = _run(
        'say weekday_count_in_quarter("2026-12-23", 4);'
        'say weekday_count_in_quarter("2026-12-23", 1);'
        'say weekday_count_in_quarter("2024-02-29", 1);'
        'say weekday_count_in_quarter("2024-02-29", 4);',
        capsys,
    )
    assert out == (
        "AURORA: 14\n"
        "AURORA: 13\n"
        "AURORA: 13\n"
        "AURORA: 13\n"
    )


# 📌 年度の四半期の初めと終わり（日時入力は時刻を保つ）
def test_start_and_end_of_fiscal_quarter(capsys):
    out = _run(
        'say start_of_fiscal_quarter("2026-05-15");'
        'say end_of_fiscal_quarter("2026-05-15");'
        'say start_of_fiscal_quarter("2026-12-23");'
        'say end_of_fiscal_quarter("2026-12-23 13:05:09");'
        'say start_of_fiscal_quarter("2027-02-15");'
        'say end_of_fiscal_quarter("2027-02-15");'
        'say start_of_fiscal_quarter("9999-12-31");'
        'say end_of_fiscal_quarter("9999-12-31");'
        'say start_of_fiscal_quarter("0001-02-01");'
        'say end_of_fiscal_quarter("0001-02-01");',
        capsys,
    )
    assert out == (
        "AURORA: 2026-04-01\n"
        "AURORA: 2026-06-30\n"
        "AURORA: 2026-10-01\n"
        "AURORA: 2026-12-31 13:05:09\n"
        "AURORA: 2027-01-01\n"
        "AURORA: 2027-03-31\n"
        "AURORA: 9999-10-01\n"
        "AURORA: 9999-12-31\n"
        "AURORA: 0001-01-01\n"
        "AURORA: 0001-03-31\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_first_day_of_year("2026/01/01");',
        'say is_last_day_of_year(2026);',
        'say is_same_time("2026-12-23", 1);',
        'say add_half_years("2026-12-23", 1.5);',
        'say add_half_years("9999-12-31", 1);',
        'say add_half_years("0001-01-01", -1);',
        'say half_years_between("2026-12-23", "あした");',
        'say days_remaining_in_week("2026-13-01");',
        'say business_days_in_half_year(2026);',
        'say weekend_days_in_fiscal_year("0001-02-01");',
        'say business_days_in_fiscal_year("0001-02-01");',
        'say weekday_count_in_quarter("2026-12-23", 0);',
        'say weekday_count_in_quarter("2026-12-23", 8);',
        'say weekday_count_in_quarter("2026-12-23", 1.5);',
        'say start_of_fiscal_quarter("あした");'
        "say end_of_fiscal_quarter(2026);",
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe add_half_years(day, amount) { serve "半期後"; }'
        'say add_half_years("2026-12-23", 1);',
        capsys,
    )
    assert out == "AURORA: 半期後\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "is_first_day_of_year" in out
    assert "end_of_fiscal_quarter" in out
