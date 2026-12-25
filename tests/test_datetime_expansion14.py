"""Phase 164 日付と時刻の拡充 14 のテスト（#164）。

年代・世紀・千年紀の終わる年、何年目か、過ぎた年数、残り
年数、うるう年の数を、字句解析から評価まで通して確認する。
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


# 📌 年代・世紀・千年紀の終わる年
def test_period_end_years(capsys):
    out = _run(
        'say decade_end_year("2026-12-23");'
        'say century_end_year("2026-12-23 13:05:09");'
        'say millennium_end_year("2026-12-23");'
        'say decade_end_year("1999-12-31");'
        'say century_end_year("1999-12-31");'
        'say millennium_end_year("1999-12-31");'
        'say decade_end_year("0005-01-01");'
        'say century_end_year("0050-01-01");'
        'say millennium_end_year("0500-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 2029\n"
        "AURORA: 2099\n"
        "AURORA: 2999\n"
        "AURORA: 1999\n"
        "AURORA: 1999\n"
        "AURORA: 1999\n"
        "AURORA: 9\n"
        "AURORA: 99\n"
        "AURORA: 999\n"
    )


# 📌 年代・世紀・千年紀の何年目か
def test_year_in_periods(capsys):
    out = _run(
        'say year_in_decade("2026-12-23");'
        'say year_in_century("2026-12-23");'
        'say year_in_millennium("2026-12-23 13:05:09");'
        'say year_in_decade("2020-01-01");'
        'say year_in_century("2000-01-01");'
        'say year_in_millennium("2000-01-01");'
        'say year_in_decade("2029-12-31");'
        'say year_in_century("2099-12-31");'
        'say year_in_millennium("2999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 7\n"
        "AURORA: 27\n"
        "AURORA: 27\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 10\n"
        "AURORA: 100\n"
        "AURORA: 1000\n"
    )


# 📌 年代・世紀・千年紀で過ぎた年数
def test_years_elapsed_in_periods(capsys):
    out = _run(
        'say years_elapsed_in_decade("2026-12-23");'
        'say years_elapsed_in_century("2026-12-23");'
        'say years_elapsed_in_millennium("2026-12-23");'
        'say years_elapsed_in_decade("2020-01-01");'
        'say years_elapsed_in_century("2000-01-01");'
        'say years_elapsed_in_millennium("2000-01-01");'
        'say years_elapsed_in_decade("0005-01-01");'
        'say years_elapsed_in_century("0050-01-01");'
        'say years_elapsed_in_millennium("0500-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 6\n"
        "AURORA: 26\n"
        "AURORA: 26\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 5\n"
        "AURORA: 50\n"
        "AURORA: 500\n"
    )


# 📌 年代・世紀・千年紀の残り年数
def test_years_remaining_in_periods(capsys):
    out = _run(
        'say years_remaining_in_decade("2026-12-23");'
        'say years_remaining_in_century("2026-12-23");'
        'say years_remaining_in_millennium("2026-12-23");'
        'say years_remaining_in_decade("2029-12-31");'
        'say years_remaining_in_century("2099-12-31");'
        'say years_remaining_in_millennium("2999-12-31");'
        'say years_remaining_in_decade("0005-01-01");'
        'say years_remaining_in_century("0050-01-01");'
        'say years_remaining_in_millennium("0500-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 3\n"
        "AURORA: 73\n"
        "AURORA: 973\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 4\n"
        "AURORA: 49\n"
        "AURORA: 499\n"
    )


# 📌 年代・世紀・千年紀のうるう年の数
def test_leap_years_in_periods(capsys):
    out = _run(
        'say leap_years_in_decade("2026-12-23");'
        'say leap_years_in_century("2026-12-23");'
        'say leap_years_in_millennium("2026-12-23");'
        'say leap_years_in_decade("1999-12-31");'
        'say leap_years_in_century("1999-12-31");'
        'say leap_years_in_millennium("1999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 3\n"
        "AURORA: 25\n"
        "AURORA: 243\n"
        "AURORA: 2\n"
        "AURORA: 24\n"
        "AURORA: 242\n"
    )


# 📌 範囲外・形の違う入力は日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say decade_end_year("あした");',
        'say century_end_year(2026);',
        'say year_in_millennium("2026-02-30");',
        'say years_elapsed_in_decade(20261223);',
        'say years_remaining_in_century("あした");',
        'say leap_years_in_decade("0005-01-01");',
        'say leap_years_in_century("0050-01-01");',
        'say leap_years_in_millennium("0500-01-01");',
        'say leap_years_in_millennium(2026);',
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe decade_end_year(day) { serve "年代の終わる年"; }'
        'say decade_end_year("2026-12-23");',
        capsys,
    )
    assert out == "AURORA: 年代の終わる年\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "decade_end_year" in out
    assert "leap_years_in_millennium" in out
