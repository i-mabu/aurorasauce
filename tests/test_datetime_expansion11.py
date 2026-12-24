"""Phase 138 日付と時刻の拡充 11 のテスト（#138）。

半期と週の初めと終わりの判定、千年紀の加減と差、
年代の初めと終わり・日数・残り日数・営業日と週末の日数、
年代の曜日の数を、字句解析から評価まで通して確認する。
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


# 📌 半期と週の初め・終わりの判定
def test_first_last_day_of_half_year_and_week(capsys):
    out = _run(
        'say is_first_day_of_half_year("2026-01-01 13:05:09");'
        'say is_first_day_of_half_year("2026-07-01");'
        'say is_first_day_of_half_year("2026-04-01");'
        'say is_last_day_of_half_year("2026-06-30");'
        'say is_last_day_of_half_year("2026-12-31");'
        'say is_last_day_of_half_year("2026-09-30");'
        'say is_first_day_of_week("2026-12-21");'
        'say is_first_day_of_week("2026-12-23");'
        'say is_last_day_of_week("2026-12-27");'
        'say is_last_day_of_week("2026-12-21");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 千年紀の加減と差
def test_add_and_between_millennia(capsys):
    out = _run(
        'say add_millennia("2026-12-23", 1);'
        'say add_millennia("2028-02-29 13:05:09", 1);'
        'say add_millennia("2026-12-23", -2);'
        'say add_millennia("2026-12-23", 0);'
        'say millennia_between("2026-12-23", "5026-12-23");'
        'say millennia_between("5026-12-23", "2026-12-23");'
        'say millennia_between("2026-12-23", "3026-12-22");'
        'say millennia_between("2026-12-23", "2026-12-23");',
        capsys,
    )
    assert out == (
        "AURORA: 3026-12-23\n"
        "AURORA: 3028-02-29 13:05:09\n"
        "AURORA: 0026-12-23\n"
        "AURORA: 2026-12-23\n"
        "AURORA: 3\n"
        "AURORA: -3\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
    )


# 📌 年代の初めと終わり・日数・残り日数・営業日と週末の日数
def test_decade_period(capsys):
    out = _run(
        'say start_of_decade("2026-12-23");'
        'say end_of_decade("2026-12-23 13:05:09");'
        'say start_of_decade("2020-01-01");'
        'say end_of_decade("2029-12-31");'
        'say days_in_decade("2026-12-23");'
        'say days_remaining_in_decade("2026-12-23");'
        'say days_remaining_in_decade("2029-12-31");'
        'say business_days_in_decade("2026-12-23");'
        'say weekend_days_in_decade("2026-12-23");',
        capsys,
    )
    assert out == (
        "AURORA: 2020-01-01\n"
        "AURORA: 2029-12-31 13:05:09\n"
        "AURORA: 2020-01-01\n"
        "AURORA: 2029-12-31\n"
        "AURORA: 3653\n"
        "AURORA: 1104\n"
        "AURORA: 0\n"
        "AURORA: 2609\n"
        "AURORA: 1044\n"
    )


# 📌 年代の曜日の数
def test_weekday_count_in_decade(capsys):
    out = _run(
        'say weekday_count_in_decade("2026-12-23", 1);'
        'say weekday_count_in_decade("2026-12-23", 2);'
        'say weekday_count_in_decade("2026-12-23", 7);',
        capsys,
    )
    assert out == "AURORA: 522\nAURORA: 521\nAURORA: 522\n"


# 📌 範囲外・形の違う入力は日本語エラー
@pytest.mark.parametrize(
    "source",
    [
        'say is_first_day_of_half_year("あした");',
        'say is_last_day_of_week(20261227);',
        'say add_millennia("9026-12-23", 1);',
        'say add_millennia("2026-12-23", 1.5);',
        'say millennia_between("2026-12-23", "あした");',
        'say start_of_decade("0009-12-31");',
        'say days_in_decade("0001-02-01");',
        'say weekday_count_in_decade("2026-12-23", 0);',
        'say weekday_count_in_decade("2026-12-23", 8);',
        'say weekday_count_in_decade("2026-12-23", 1.5);',
    ],
)
def test_invalid_inputs_raise_japanese_error(source):
    with pytest.raises(AslRuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    assert str(caught.value).startswith("line 1: ")


# 📌 同名レシピが組み込みより優先される
def test_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe add_millennia(day, amount) { serve "千年後"; }'
        'say add_millennia("2026-12-23", 1);',
        capsys,
    )
    assert out == "AURORA: 千年後\n"


# 📌 対話モードの :help に使い方を表示する
def test_repl_help_mentions_new_builtins(capsys):
    out = _run_repl(":help\n:quit", capsys)
    assert "is_first_day_of_half_year" in out
    assert "weekday_count_in_decade" in out
