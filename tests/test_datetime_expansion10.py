"""Phase 127 日付と時刻の拡充 10 のテスト（#127）。

年度と年度の半期の初めと終わりの判定、世紀の加減と差、
年度の半期の日数・残り日数・営業日と週末の日数、
年度の四半期と半期の曜日の数、年度の半期の番号を、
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


# 📌 年度と年度の半期の初め・終わりの判定
def test_first_last_day_of_fiscal_periods(capsys):
    out = _run(
        'say is_first_day_of_fiscal_year("2026-04-01 13:05:09");'
        'say is_first_day_of_fiscal_year("2026-04-02");'
        'say is_first_day_of_fiscal_year("2026-01-01");'
        'say is_last_day_of_fiscal_year("2027-03-31");'
        'say is_last_day_of_fiscal_year("2026-12-31");'
        'say is_first_day_of_fiscal_half_year("2026-04-01");'
        'say is_first_day_of_fiscal_half_year("2026-10-01");'
        'say is_first_day_of_fiscal_half_year("2026-07-01");'
        'say is_last_day_of_fiscal_half_year("2026-09-30");'
        'say is_last_day_of_fiscal_half_year("2027-03-31");'
        'say is_last_day_of_fiscal_half_year("2026-06-30");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 世紀の加減（月末へ寄せ、日時入力は時刻を保つ）と差
def test_add_and_count_centuries(capsys):
    out = _run(
        'say add_centuries("2026-12-23", 1);'
        'say add_centuries("2000-02-29", 1);'
        'say add_centuries("2028-02-29", 1);'
        'say add_centuries("2026-12-23 13:05:09", -1);'
        'say add_centuries("2026-12-23", 0);'
        'say centuries_between("2026-12-23", "2126-12-23");'
        'say centuries_between("2026-12-23", "2126-12-22");'
        'say centuries_between("2326-12-23", "2026-12-23");'
        'say centuries_between("2026-01-01", "2046-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 2126-12-23\n"
        "AURORA: 2100-02-28\n"
        "AURORA: 2128-02-29\n"
        "AURORA: 1926-12-23 13:05:09\n"
        "AURORA: 2026-12-23\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: -3\n"
        "AURORA: 0\n"
    )


# 📌 年度の半期の日数・残り日数・営業日と週末の日数
def test_fiscal_half_year_days(capsys):
    out = _run(
        'say days_in_fiscal_half_year("2026-12-23");'
        'say days_remaining_in_fiscal_half_year("2026-12-23");'
        'say days_remaining_in_fiscal_half_year("2027-03-31");'
        'say business_days_in_fiscal_half_year("2026-12-23");'
        'say weekend_days_in_fiscal_half_year("2026-12-23");'
        'say days_in_fiscal_half_year("2026-05-15");'
        'say days_remaining_in_fiscal_half_year("2026-05-15");'
        'say business_days_in_fiscal_half_year("2026-05-15");'
        'say weekend_days_in_fiscal_half_year("2026-05-15");'
        'say days_in_fiscal_half_year("9999-12-31");'
        'say days_remaining_in_fiscal_half_year("9999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 182\n"
        "AURORA: 98\n"
        "AURORA: 0\n"
        "AURORA: 130\n"
        "AURORA: 52\n"
        "AURORA: 183\n"
        "AURORA: 138\n"
        "AURORA: 131\n"
        "AURORA: 52\n"
        "AURORA: 183\n"
        "AURORA: 91\n"
    )


# 📌 年度の四半期と半期の曜日の数、年度の半期の番号
def test_weekday_count_and_fiscal_half_year(capsys):
    out = _run(
        'say weekday_count_in_fiscal_quarter("2026-12-23", 4);'
        'say weekday_count_in_fiscal_quarter("2027-02-15", 4);'
        'say weekday_count_in_fiscal_half_year("2026-12-23", 4);'
        'say weekday_count_in_fiscal_half_year("2026-05-15", 3);'
        'say fiscal_half_year("2026-04-01");'
        'say fiscal_half_year("2026-09-30");'
        'say fiscal_half_year("2026-10-01");'
        'say fiscal_half_year("2027-03-31 13:05:09");',
        capsys,
    )
    assert out == (
        "AURORA: 14\n"
        "AURORA: 12\n"
        "AURORA: 26\n"
        "AURORA: 27\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_first_day_of_fiscal_year("2026/04/01");',
        'say is_last_day_of_fiscal_year(2026);',
        'say is_first_day_of_fiscal_half_year("2026-13-01");',
        'say is_last_day_of_fiscal_half_year("あした");',
        'say add_centuries("2026-12-23", 1.5);',
        'say add_centuries("9999-12-31", 1);',
        'say add_centuries("0001-01-01", -1);',
        'say centuries_between("2026-12-23", "あした");',
        'say days_in_fiscal_half_year(2026);',
        'say days_in_fiscal_half_year("0001-02-01");',
        'say days_remaining_in_fiscal_half_year("2026-13-01");',
        'say business_days_in_fiscal_half_year("あした");',
        'say weekend_days_in_fiscal_half_year("0001-02-01");',
        'say weekday_count_in_fiscal_quarter("2026-12-23", 0);',
        'say weekday_count_in_fiscal_quarter("2026-12-23", 8);',
        'say weekday_count_in_fiscal_half_year("2026-12-23", 1.5);',
        'say weekday_count_in_fiscal_half_year("0001-02-01", 1);',
        'say fiscal_half_year(2026);',
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe add_centuries(day, amount) { serve "世紀後"; }'
        'say add_centuries("2026-12-23", 1);',
        capsys,
    )
    assert out == "AURORA: 世紀後\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "is_first_day_of_fiscal_year" in out
    assert "fiscal_half_year" in out
