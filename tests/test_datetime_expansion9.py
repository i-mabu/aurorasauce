"""Phase 116 日付と時刻の拡充 9 のテスト（#116）。

四半期の初めと終わり・うるう日の判定、年代の加減と差、
年度の四半期の日数・残り日数・営業日と週末の日数、
半期と年度の曜日の数、年度の半期の初めと終わりを、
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


# 📌 四半期の初め・終わりと、うるう日の判定
def test_first_last_day_of_quarter_and_leap_day(capsys):
    out = _run(
        'say is_first_day_of_quarter("2026-01-01 13:05:09");'
        'say is_first_day_of_quarter("2026-10-01");'
        'say is_first_day_of_quarter("2026-10-02");'
        'say is_first_day_of_quarter("2026-11-01");'
        'say is_last_day_of_quarter("2026-03-31");'
        'say is_last_day_of_quarter("2026-12-31");'
        'say is_last_day_of_quarter("2026-12-30");'
        'say is_last_day_of_quarter("2024-02-29");'
        'say is_leap_day("2028-02-29 13:05:09");'
        'say is_leap_day("2026-02-28");'
        'say is_leap_day("2028-03-01");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 年代の加減（月末へ寄せ、日時入力は時刻を保つ）と差
def test_add_and_count_decades(capsys):
    out = _run(
        'say add_decades("2026-12-23", 1);'
        'say add_decades("2028-02-29", 1);'
        'say add_decades("2028-02-29", 4);'
        'say add_decades("2026-12-23 13:05:09", -2);'
        'say add_decades("2026-12-23", 0);'
        'say decades_between("2026-12-23", "2036-12-23");'
        'say decades_between("2026-12-23", "2036-12-22");'
        'say decades_between("2056-12-23", "2026-12-23");'
        'say decades_between("2026-01-01", "2028-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 2036-12-23\n"
        "AURORA: 2038-02-28\n"
        "AURORA: 2068-02-29\n"
        "AURORA: 2006-12-23 13:05:09\n"
        "AURORA: 2026-12-23\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: -3\n"
        "AURORA: 0\n"
    )


# 📌 年度の四半期の日数・残り日数・営業日と週末の日数
def test_fiscal_quarter_days(capsys):
    out = _run(
        'say days_in_fiscal_quarter("2026-12-23");'
        'say days_remaining_in_fiscal_quarter("2026-12-23");'
        'say days_remaining_in_fiscal_quarter("2026-12-31");'
        'say business_days_in_fiscal_quarter("2026-12-23");'
        'say weekend_days_in_fiscal_quarter("2026-12-23");'
        'say days_in_fiscal_quarter("2026-05-15");'
        'say days_remaining_in_fiscal_quarter("2026-05-15");'
        'say business_days_in_fiscal_quarter("2026-05-15");'
        'say weekend_days_in_fiscal_quarter("2026-05-15");'
        'say days_in_fiscal_quarter("0001-02-01");'
        'say business_days_in_fiscal_quarter("0001-02-01");'
        'say weekend_days_in_fiscal_quarter("0001-02-01");',
        capsys,
    )
    assert out == (
        "AURORA: 92\n"
        "AURORA: 8\n"
        "AURORA: 0\n"
        "AURORA: 66\n"
        "AURORA: 26\n"
        "AURORA: 91\n"
        "AURORA: 46\n"
        "AURORA: 65\n"
        "AURORA: 26\n"
        "AURORA: 90\n"
        "AURORA: 65\n"
        "AURORA: 25\n"
    )


# 📌 半期と年度の曜日の数
def test_weekday_count_in_half_and_fiscal_year(capsys):
    out = _run(
        'say weekday_count_in_half_year("2026-12-23", 4);'
        'say weekday_count_in_half_year("2024-02-29", 1);'
        'say weekday_count_in_half_year("2024-02-29", 4);'
        'say weekday_count_in_fiscal_year("2026-12-23", 4);'
        'say weekday_count_in_fiscal_year("2023-04-01", 4);'
        'say weekday_count_in_fiscal_year("2024-03-31", 1);',
        capsys,
    )
    assert out == (
        "AURORA: 27\n"
        "AURORA: 26\n"
        "AURORA: 26\n"
        "AURORA: 52\n"
        "AURORA: 52\n"
        "AURORA: 52\n"
    )


# 📌 年度の半期の初めと終わり（日時入力は時刻を保つ）
def test_start_and_end_of_fiscal_half_year(capsys):
    out = _run(
        'say start_of_fiscal_half_year("2026-05-15");'
        'say end_of_fiscal_half_year("2026-05-15");'
        'say start_of_fiscal_half_year("2026-12-23");'
        'say end_of_fiscal_half_year("2026-12-23 13:05:09");'
        'say start_of_fiscal_half_year("2027-02-15");'
        'say end_of_fiscal_half_year("2027-02-15");'
        'say start_of_fiscal_half_year("9999-12-31");'
        'say end_of_fiscal_half_year("0001-02-01");',
        capsys,
    )
    assert out == (
        "AURORA: 2026-04-01\n"
        "AURORA: 2026-09-30\n"
        "AURORA: 2026-10-01\n"
        "AURORA: 2027-03-31 13:05:09\n"
        "AURORA: 2026-10-01\n"
        "AURORA: 2027-03-31\n"
        "AURORA: 9999-10-01\n"
        "AURORA: 0001-03-31\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_first_day_of_quarter("2026/10/01");',
        'say is_last_day_of_quarter(2026);',
        'say is_leap_day("2026-02-29");',
        'say add_decades("2026-12-23", 1.5);',
        'say add_decades("9999-12-31", 1);',
        'say add_decades("0001-01-01", -1);',
        'say decades_between("2026-12-23", "あした");',
        'say days_in_fiscal_quarter(2026);',
        'say days_remaining_in_fiscal_quarter("2026-13-01");',
        'say business_days_in_fiscal_quarter("あした");',
        'say weekday_count_in_half_year("2026-12-23", 0);',
        'say weekday_count_in_half_year("2026-12-23", 8);',
        'say weekday_count_in_fiscal_year("2026-12-23", 1.5);',
        'say weekday_count_in_fiscal_year("0001-02-01", 1);',
        'say start_of_fiscal_half_year("0001-02-01");',
        'say end_of_fiscal_half_year("9999-12-31");',
        'say start_of_fiscal_half_year("あした");'
        "say end_of_fiscal_half_year(2026);",
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe add_decades(day, amount) { serve "年代後"; }'
        'say add_decades("2026-12-23", 1);',
        capsys,
    )
    assert out == "AURORA: 年代後\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "is_first_day_of_quarter" in out
    assert "end_of_fiscal_half_year" in out
