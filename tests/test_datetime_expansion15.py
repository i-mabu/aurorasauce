"""Phase 168 日付と時刻の拡充 15 のテスト（#172）。

年代・世紀・千年紀で過ぎた日数と月数、残り月数、平年の数、
最初のうるう年を、字句解析から評価まで通して確認する。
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


# 📌 年代・世紀・千年紀で過ぎた日数
def test_days_elapsed_in_periods(capsys):
    out = _run(
        'say days_elapsed_in_decade("2026-12-23");'
        'say days_elapsed_in_century("2026-12-23 13:05:09");'
        'say days_elapsed_in_millennium("2026-12-23");'
        'say days_elapsed_in_decade("2020-01-01");'
        'say days_elapsed_in_century("2000-01-01");'
        'say days_elapsed_in_millennium("2000-01-01");'
        'say days_elapsed_in_decade("2029-12-31");'
        'say days_elapsed_in_century("2099-12-31");'
        'say days_elapsed_in_millennium("2999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 2548\n"
        "AURORA: 9853\n"
        "AURORA: 9853\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 3652\n"
        "AURORA: 36524\n"
        "AURORA: 365242\n"
    )


# 📌 年代・世紀・千年紀で過ぎた月数
def test_months_elapsed_in_periods(capsys):
    out = _run(
        'say months_elapsed_in_decade("2026-12-23");'
        'say months_elapsed_in_century("2026-12-23 13:05:09");'
        'say months_elapsed_in_millennium("2026-12-23");'
        'say months_elapsed_in_decade("2020-01-01");'
        'say months_elapsed_in_century("2000-01-01");'
        'say months_elapsed_in_millennium("2000-01-01");'
        'say months_elapsed_in_decade("0005-01-01");'
        'say months_elapsed_in_century("0050-01-01");'
        'say months_elapsed_in_millennium("0500-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 83\n"
        "AURORA: 323\n"
        "AURORA: 323\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 60\n"
        "AURORA: 600\n"
        "AURORA: 6000\n"
    )


# 📌 年代・世紀・千年紀の残り月数
def test_months_remaining_in_periods(capsys):
    out = _run(
        'say months_remaining_in_decade("2026-12-23");'
        'say months_remaining_in_century("2026-12-23");'
        'say months_remaining_in_millennium("2026-12-23");'
        'say months_remaining_in_decade("2029-12-31");'
        'say months_remaining_in_century("2099-12-31");'
        'say months_remaining_in_millennium("2999-12-31");'
        'say months_remaining_in_decade("0005-01-01");'
        'say months_remaining_in_century("0050-01-01");'
        'say months_remaining_in_millennium("0500-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 36\n"
        "AURORA: 876\n"
        "AURORA: 11676\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 59\n"
        "AURORA: 599\n"
        "AURORA: 5999\n"
    )


# 📌 年代・世紀・千年紀の平年の数
def test_common_years_in_periods(capsys):
    out = _run(
        'say common_years_in_decade("2026-12-23");'
        'say common_years_in_century("2026-12-23");'
        'say common_years_in_millennium("2026-12-23");'
        'say common_years_in_decade("1999-12-31");'
        'say common_years_in_century("1999-12-31");'
        'say common_years_in_millennium("1999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 7\n"
        "AURORA: 75\n"
        "AURORA: 757\n"
        "AURORA: 8\n"
        "AURORA: 76\n"
        "AURORA: 758\n"
    )


# 📌 年代・世紀・千年紀の最初のうるう年
def test_first_leap_year_in_periods(capsys):
    out = _run(
        'say first_leap_year_in_decade("2026-12-23");'
        'say first_leap_year_in_century("2026-12-23");'
        'say first_leap_year_in_millennium("2026-12-23");'
        'say first_leap_year_in_decade("1999-12-31");'
        'say first_leap_year_in_century("1999-12-31");'
        'say first_leap_year_in_millennium("1999-12-31");'
        'say first_leap_year_in_decade("2100-06-15");'
        'say first_leap_year_in_century("2100-06-15");'
        'say first_leap_year_in_millennium("2100-06-15");',
        capsys,
    )
    assert out == (
        "AURORA: 2020\n"
        "AURORA: 2000\n"
        "AURORA: 2000\n"
        "AURORA: 1992\n"
        "AURORA: 1904\n"
        "AURORA: 1004\n"
        "AURORA: 2104\n"
        "AURORA: 2104\n"
        "AURORA: 2000\n"
    )


# 📌 範囲外・形の違う入力は日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say days_elapsed_in_decade("あした");',
        'say months_elapsed_in_century(2026);',
        'say months_remaining_in_millennium("2026-02-30");',
        'say common_years_in_decade(20261223);',
        'say first_leap_year_in_century("あした");',
        'say days_elapsed_in_decade("0005-01-01");',
        'say common_years_in_century("0050-01-01");',
        'say first_leap_year_in_millennium("0500-01-01");',
        'say common_years_in_millennium(2026);',
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe days_elapsed_in_decade(day) { serve "過ぎた日数"; }'
        'say days_elapsed_in_decade("2026-12-23");',
        capsys,
    )
    assert out == "AURORA: 過ぎた日数\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "days_elapsed_in_decade" in out
    assert "first_leap_year_in_millennium" in out
