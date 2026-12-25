"""Phase 172 日付と時刻の拡充 16 のテスト（#178）。

年代・世紀・千年紀の月数、過ぎた週数と残り週数、過ぎた
営業日と週末の日数を、字句解析から評価まで通して確認する。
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


# 📌 年代・世紀・千年紀の月数
def test_months_in_periods(capsys):
    out = _run(
        'say months_in_decade("2026-12-23");'
        'say months_in_century("2026-12-23 13:05:09");'
        'say months_in_millennium("2026-12-23");'
        'say months_in_decade("0005-01-01");'
        'say months_in_century("0050-01-01");'
        'say months_in_millennium("0500-01-01");',
        capsys,
    )
    assert out == (
        "AURORA: 120\n"
        "AURORA: 1200\n"
        "AURORA: 12000\n"
        "AURORA: 120\n"
        "AURORA: 1200\n"
        "AURORA: 12000\n"
    )


# 📌 年代・世紀・千年紀で過ぎた週数
def test_weeks_elapsed_in_periods(capsys):
    out = _run(
        'say weeks_elapsed_in_decade("2026-12-23");'
        'say weeks_elapsed_in_century("2026-12-23 13:05:09");'
        'say weeks_elapsed_in_millennium("2026-12-23");'
        'say weeks_elapsed_in_decade("2020-01-01");'
        'say weeks_elapsed_in_century("2000-01-01");'
        'say weeks_elapsed_in_millennium("2000-01-01");'
        'say weeks_elapsed_in_decade("2029-12-31");'
        'say weeks_elapsed_in_century("2099-12-31");'
        'say weeks_elapsed_in_millennium("2999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 364\n"
        "AURORA: 1407\n"
        "AURORA: 1407\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 521\n"
        "AURORA: 5217\n"
        "AURORA: 52177\n"
    )


# 📌 年代・世紀・千年紀の残り週数
def test_weeks_remaining_in_periods(capsys):
    out = _run(
        'say weeks_remaining_in_decade("2026-12-23");'
        'say weeks_remaining_in_century("2026-12-23");'
        'say weeks_remaining_in_millennium("2026-12-23");'
        'say weeks_remaining_in_decade("2020-01-01");'
        'say weeks_remaining_in_century("2000-01-01");'
        'say weeks_remaining_in_millennium("2000-01-01");'
        'say weeks_remaining_in_decade("2029-12-31");'
        'say weeks_remaining_in_century("2099-12-31");'
        'say weeks_remaining_in_millennium("2999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 157\n"
        "AURORA: 3810\n"
        "AURORA: 50769\n"
        "AURORA: 521\n"
        "AURORA: 5217\n"
        "AURORA: 52177\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
    )


# 📌 年代・世紀・千年紀で過ぎた営業日
def test_business_days_elapsed_in_periods(capsys):
    out = _run(
        'say business_days_elapsed_in_decade("2026-12-23");'
        'say business_days_elapsed_in_century("2026-12-23");'
        'say business_days_elapsed_in_millennium("2026-12-23");'
        'say business_days_elapsed_in_decade("2020-01-01");'
        'say business_days_elapsed_in_century("2000-01-01");'
        'say business_days_elapsed_in_millennium("2000-01-01");'
        'say business_days_elapsed_in_decade("2020-01-02");'
        'say business_days_elapsed_in_century("2000-01-02");'
        'say business_days_elapsed_in_decade("2029-12-31");'
        'say business_days_elapsed_in_century("2099-12-31");'
        'say business_days_elapsed_in_millennium("2999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 1820\n"
        "AURORA: 7037\n"
        "AURORA: 7037\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 2608\n"
        "AURORA: 26088\n"
        "AURORA: 260886\n"
    )


# 📌 年代・世紀・千年紀で過ぎた週末の日数
def test_weekend_days_elapsed_in_periods(capsys):
    out = _run(
        'say weekend_days_elapsed_in_decade("2026-12-23");'
        'say weekend_days_elapsed_in_century("2026-12-23");'
        'say weekend_days_elapsed_in_millennium("2026-12-23");'
        'say weekend_days_elapsed_in_decade("2020-01-01");'
        'say weekend_days_elapsed_in_century("2000-01-01");'
        'say weekend_days_elapsed_in_millennium("2000-01-01");'
        'say weekend_days_elapsed_in_decade("2020-01-02");'
        'say weekend_days_elapsed_in_century("2000-01-02");'
        'say weekend_days_elapsed_in_decade("2029-12-31");'
        'say weekend_days_elapsed_in_century("2099-12-31");'
        'say weekend_days_elapsed_in_millennium("2999-12-31");',
        capsys,
    )
    assert out == (
        "AURORA: 728\n"
        "AURORA: 2816\n"
        "AURORA: 2816\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 1044\n"
        "AURORA: 10436\n"
        "AURORA: 104356\n"
    )


# 📌 範囲外・形の違う入力は日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say months_in_decade("あした");',
        'say weeks_elapsed_in_century(2026);',
        'say weeks_remaining_in_millennium("2026-02-30");',
        'say business_days_elapsed_in_decade(20261223);',
        'say weekend_days_elapsed_in_century("あした");',
        'say weeks_elapsed_in_decade("0005-01-01");',
        'say weeks_remaining_in_century("0050-01-01");',
        'say business_days_elapsed_in_millennium("0500-01-01");',
        'say weekend_days_elapsed_in_millennium(2026);',
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe months_in_decade(day) { serve "月数"; }'
        'say months_in_decade("2026-12-23");',
        capsys,
    )
    assert out == "AURORA: 月数\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "months_in_decade" in out
    assert "weekend_days_elapsed_in_millennium" in out
