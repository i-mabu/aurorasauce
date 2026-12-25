"""Phase 160 日付と時刻の拡充 13 のテスト（#160）。

千年紀の初めと終わりの判定、同じ千年紀かの判定、千年紀の
初めと終わり・日数・残り日数・営業日と週末の日数、千年紀の
曜日の数、年代・世紀・千年紀の始まる年を、字句解析から
評価まで通して確認する。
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


# 📌 千年紀の初め・終わりの判定
def test_first_last_day_of_millennium(capsys):
    out = _run(
        'say is_first_day_of_millennium("2000-01-01 13:05:09");'
        'say is_first_day_of_millennium("2026-01-01");'
        'say is_last_day_of_millennium("2999-12-31");'
        'say is_last_day_of_millennium("2099-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 同じ千年紀かの判定
def test_is_same_millennium(capsys):
    out = _run(
        'say is_same_millennium("2026-12-23", "2999-01-01");'
        'say is_same_millennium("2026-12-23", "3000-01-01");'
        'say is_same_millennium("2000-01-01", "1999-12-31");'
        'say is_same_millennium("2000-01-01 13:05:09", "2999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


# 📌 千年紀の初めと終わり・日数・残り日数・営業日と週末の日数
def test_millennium_period(capsys):
    out = _run(
        'say start_of_millennium("2026-12-23");'
        'say end_of_millennium("2026-12-23 13:05:09");'
        'say start_of_millennium("2000-01-01");'
        'say end_of_millennium("2999-12-31");'
        'say days_in_millennium("2026-12-23");'
        'say days_in_millennium("1500-06-15");'
        'say days_remaining_in_millennium("2026-12-23");'
        'say days_remaining_in_millennium("2999-12-31");'
        'say business_days_in_millennium("2026-12-23");'
        'say weekend_days_in_millennium("2026-12-23");',
        capsys,
    )
    assert out == (
        "AURORA: 2000-01-01\n"
        "AURORA: 2999-12-31 13:05:09\n"
        "AURORA: 2000-01-01\n"
        "AURORA: 2999-12-31\n"
        "AURORA: 365243\n"
        "AURORA: 365242\n"
        "AURORA: 355389\n"
        "AURORA: 0\n"
        "AURORA: 260887\n"
        "AURORA: 104356\n"
    )


# 📌 千年紀の曜日の数
def test_weekday_count_in_millennium(capsys):
    out = _run(
        'say weekday_count_in_millennium("2026-12-23", 1);'
        'say weekday_count_in_millennium("2026-12-23", 5);'
        'say weekday_count_in_millennium("2026-12-23", 7);',
        capsys,
    )
    assert out == "AURORA: 52178\nAURORA: 52177\nAURORA: 52178\n"


# 📌 年代・世紀・千年紀の始まる年
def test_start_years(capsys):
    out = _run(
        'say decade_start_year("2026-12-23");'
        'say century_start_year("2026-12-23");'
        'say millennium_start_year("2026-12-23");'
        'say decade_start_year("1999-12-31 13:05:09");'
        'say century_start_year("1999-12-31");'
        'say millennium_start_year("1999-12-31");'
        'say decade_start_year("0005-01-01");'
        'say century_start_year("0050-01-01");'
        'say millennium_start_year("0500-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 2020\n"
        "AURORA: 2000\n"
        "AURORA: 2000\n"
        "AURORA: 1990\n"
        "AURORA: 1900\n"
        "AURORA: 1000\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
    )


# 📌 範囲外・形の違う入力は日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_first_day_of_millennium("あした");',
        'say is_last_day_of_millennium(29991231);',
        'say is_same_millennium("2026-12-23", "あした");',
        'say is_same_millennium(2026, "2026-12-23");',
        'say start_of_millennium("0999-12-31");',
        'say days_in_millennium("0001-02-01");',
        'say weekday_count_in_millennium("2026-12-23", 0);',
        'say weekday_count_in_millennium("2026-12-23", 8);',
        'say weekday_count_in_millennium("2026-12-23", 1.5);',
        'say decade_start_year("あした");',
        'say millennium_start_year(2026);',
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe start_of_millennium(day) { serve "千年紀の初め"; }'
        'say start_of_millennium("2026-12-23");',
        capsys,
    )
    assert out == "AURORA: 千年紀の初め\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "is_first_day_of_millennium" in out
    assert "millennium_start_year" in out
