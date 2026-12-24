"""Phase 149 日付と時刻の拡充 12 のテスト（#149）。

年代と世紀の初めと終わりの判定、同じ年代・世紀かの判定、
世紀の初めと終わり・日数・残り日数・営業日と週末の日数、
世紀の曜日の数を、字句解析から評価まで通して確認する。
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


# 📌 年代と世紀の初め・終わりの判定
def test_first_last_day_of_decade_and_century(capsys):
    out = _run(
        'say is_first_day_of_decade("2020-01-01 13:05:09");'
        'say is_first_day_of_decade("2026-01-01");'
        'say is_last_day_of_decade("2029-12-31");'
        'say is_last_day_of_decade("2026-12-31");'
        'say is_first_day_of_century("2000-01-01");'
        'say is_first_day_of_century("2020-01-01");'
        'say is_last_day_of_century("2099-12-31");'
        'say is_last_day_of_century("2029-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 同じ年代・世紀かの判定
def test_is_same_decade_and_century(capsys):
    out = _run(
        'say is_same_decade("2026-12-23", "2029-01-01");'
        'say is_same_decade("2026-12-23", "2030-01-01");'
        'say is_same_decade("2020-01-01", "2019-12-31");'
        'say is_same_century("2026-12-23", "2099-12-31");'
        'say is_same_century("2026-12-23", "1999-12-31");'
        'say is_same_century("2000-01-01 13:05:09", "2099-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


# 📌 世紀の初めと終わり・日数・残り日数・営業日と週末の日数
def test_century_period(capsys):
    out = _run(
        'say start_of_century("2026-12-23");'
        'say end_of_century("2026-12-23 13:05:09");'
        'say start_of_century("2000-01-01");'
        'say end_of_century("2099-12-31");'
        'say days_in_century("2026-12-23");'
        'say days_in_century("1950-06-15");'
        'say days_remaining_in_century("2026-12-23");'
        'say days_remaining_in_century("2099-12-31");'
        'say business_days_in_century("2026-12-23");'
        'say weekend_days_in_century("2026-12-23");',
        capsys,
    )
    assert out == (
        "AURORA: 2000-01-01\n"
        "AURORA: 2099-12-31 13:05:09\n"
        "AURORA: 2000-01-01\n"
        "AURORA: 2099-12-31\n"
        "AURORA: 36525\n"
        "AURORA: 36524\n"
        "AURORA: 26671\n"
        "AURORA: 0\n"
        "AURORA: 26089\n"
        "AURORA: 10436\n"
    )


# 📌 世紀の曜日の数
def test_weekday_count_in_century(capsys):
    out = _run(
        'say weekday_count_in_century("2026-12-23", 1);'
        'say weekday_count_in_century("2026-12-23", 5);'
        'say weekday_count_in_century("2026-12-23", 7);',
        capsys,
    )
    assert out == "AURORA: 5218\nAURORA: 5217\nAURORA: 5218\n"


# 📌 範囲外・形の違う入力は日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_first_day_of_decade("あした");',
        'say is_last_day_of_century(20991231);',
        'say is_same_decade("2026-12-23", "あした");',
        'say is_same_century(2026, "2026-12-23");',
        'say start_of_century("0099-12-31");',
        'say days_in_century("0001-02-01");',
        'say weekday_count_in_century("2026-12-23", 0);',
        'say weekday_count_in_century("2026-12-23", 8);',
        'say weekday_count_in_century("2026-12-23", 1.5);',
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe start_of_century(day) { serve "世紀の初め"; }'
        'say start_of_century("2026-12-23");',
        capsys,
    )
    assert out == "AURORA: 世紀の初め\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "is_first_day_of_decade" in out
    assert "weekday_count_in_century" in out
