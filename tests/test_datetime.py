"""Phase 11 日付・時刻の組み込みのテスト（#11）。

today / now・要素の取り出し・加算・差・整形を、字句解析から
評価まで通して確認する。現在時刻は評価器へ差し込む時計
（clock）で固定し、実行する日によらず同じ結果になる。
"""

import datetime
import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]

# 📅 固定する現在時刻。2026-12-23 は水曜日。
FIXED = datetime.datetime(2026, 12, 23, 13, 5, 9)


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator(clock=lambda: FIXED).evaluate(_parse(source))
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 現在の日付・時刻
def test_today_and_now_use_injected_clock(capsys):
    out = _run("say today(); say now();", capsys)

    assert out == "AURORA: 2026-12-23\nAURORA: 2026-12-23 13:05:09\n"


def test_today_without_clock_is_a_date_string(capsys):
    Evaluator().evaluate(_parse("say count(today());"))
    out = capsys.readouterr().out

    assert out == "AURORA: 10\n"


def test_clock_accepts_date_and_aware_datetime(capsys):
    Evaluator(clock=lambda: datetime.date(2026, 1, 2)).evaluate(
        _parse("say now();")
    )
    assert capsys.readouterr().out == "AURORA: 2026-01-02 00:00:00\n"

    aware = datetime.datetime(
        2026, 12, 23, 13, 5, 9, tzinfo=datetime.timezone.utc
    )
    Evaluator(clock=lambda: aware).evaluate(_parse("say today();"))
    out = capsys.readouterr().out

    # 📅 時差付きはローカル時刻へ直すので、日付は環境で変わりうる。
    assert out.startswith("AURORA: 2026-12-2")


# 📌 日付・日時の作成
def test_date_and_datetime_zero_pad(capsys):
    out = _run(
        "say date(2026, 1, 2); say datetime(2026, 1, 2, 3, 4, 5);",
        capsys,
    )

    assert out == "AURORA: 2026-01-02\nAURORA: 2026-01-02 03:04:05\n"


def test_date_accepts_leap_day(capsys):
    out = _run("say date(2028, 2, 29);", capsys)

    assert out == "AURORA: 2028-02-29\n"


@pytest.mark.parametrize(
    "source",
    [
        "say date(2026, 2, 30);",
        "say date(2026, 13, 1);",
        "say date(2026, 0, 1);",
        "say date(0, 1, 1);",
        "say datetime(2026, 12, 23, 24, 0, 0);",
        "say datetime(2026, 12, 23, 0, 60, 0);",
        "say datetime(2026, 12, 23, 0, 0, 60);",
    ],
)
def test_nonexistent_date_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="存在しません"):
        _run(source, capsys)


def test_date_arguments_must_be_integers(capsys):
    with pytest.raises(RuntimeError, match="date の年は数値"):
        _run('say date("2026", 12, 23);', capsys)
    with pytest.raises(RuntimeError, match="date の月は整数"):
        _run("say date(2026, 12.5, 23);", capsys)
    with pytest.raises(RuntimeError, match="date の日は数値"):
        _run("say date(2026, 12, true);", capsys)


def test_date_arity_is_checked(capsys):
    with pytest.raises(RuntimeError, match="date の引数は 3 個"):
        _run("say date(2026, 12);", capsys)
    with pytest.raises(RuntimeError, match="today の引数は 0 個"):
        _run("say today(1);", capsys)


# 📌 要素の取り出し
def test_parts_of_datetime(capsys):
    out = _run(
        'add moment = "2026-12-23 13:05:09";'
        "say year(moment); say month(moment); say day(moment);"
        "say hour(moment); say minute(moment); say second(moment);",
        capsys,
    )

    assert out == (
        "AURORA: 2026\nAURORA: 12\nAURORA: 23\n"
        "AURORA: 13\nAURORA: 5\nAURORA: 9\n"
    )


def test_time_parts_of_date_only_are_zero(capsys):
    out = _run(
        'say hour("2026-12-23"); say minute("2026-12-23");'
        'say second("2026-12-23");',
        capsys,
    )

    assert out == "AURORA: 0\nAURORA: 0\nAURORA: 0\n"


def test_weekday_is_japanese(capsys):
    out = _run(
        'say weekday("2026-12-21"); say weekday("2026-12-23");'
        'say weekday("2026-12-27");',
        capsys,
    )

    assert out == "AURORA: 月曜日\nAURORA: 水曜日\nAURORA: 日曜日\n"


def test_t_separator_is_accepted(capsys):
    out = _run('say hour("2026-12-23T13:05:09");', capsys)

    assert out == "AURORA: 13\n"


@pytest.mark.parametrize(
    "source",
    [
        'say year("2026/12/23");',
        'say year("2026-12-3");',
        'say year("あした");',
        'say year("2026-02-30");',
        'say year("2026-12-23 25:00:00");',
        "say year(20261223);",
        "say year(true);",
        'say year(["2026-12-23"]);',
    ],
)
def test_invalid_date_text_is_error(source, capsys):
    with pytest.raises(RuntimeError):
        _run(source, capsys)


def test_invalid_date_error_has_line_number(capsys):
    with pytest.raises(RuntimeError, match=r"line 2:"):
        _run('say "x";\nsay year("あした");', capsys)


# 📌 加算
def test_add_days(capsys):
    out = _run(
        'say add_days("2026-12-23", 7);'
        'say add_days("2026-12-23", -23);'
        'say add_days("2026-12-23 13:05:09", 1);',
        capsys,
    )

    assert out == (
        "AURORA: 2026-12-30\n"
        "AURORA: 2026-11-30\n"
        "AURORA: 2026-12-24 13:05:09\n"
    )


def test_add_time_units(capsys):
    out = _run(
        'say add_hours("2026-12-23 13:05:09", 12);'
        'say add_minutes("2026-12-23", 90);'
        'say add_seconds("2026-12-23 13:05:09", -9);',
        capsys,
    )

    assert out == (
        "AURORA: 2026-12-24 01:05:09\n"
        "AURORA: 2026-12-23 01:30:00\n"
        "AURORA: 2026-12-23 13:05:00\n"
    )


def test_add_amount_must_be_integer(capsys):
    with pytest.raises(RuntimeError, match="add_days の足す数は整数"):
        _run('say add_days("2026-12-23", 1.5);', capsys)


def test_add_overflow_is_error(capsys):
    with pytest.raises(RuntimeError, match="日付の範囲を超えました"):
        _run('say add_days("9999-12-31", 1);', capsys)
    with pytest.raises(RuntimeError, match="日付の範囲を超えました"):
        _run('say add_days("0001-01-01", -1);', capsys)


# 📌 差
def test_days_between(capsys):
    out = _run(
        'say days_between("2026-12-23", "2027-01-01");'
        'say days_between("2027-01-01", "2026-12-23");'
        'say days_between("2026-12-23 23:00:00",'
        ' "2026-12-24 01:00:00");',
        capsys,
    )

    assert out == "AURORA: 9\nAURORA: -9\nAURORA: 1\n"


def test_seconds_between(capsys):
    out = _run(
        'say seconds_between("2026-12-23 13:05:09",'
        ' "2026-12-23 14:05:09");'
        'say seconds_between("2026-12-24", "2026-12-23");',
        capsys,
    )

    assert out == "AURORA: 3600\nAURORA: -86400\n"


# 📌 整形
def test_format_date(capsys):
    out = _run(
        'say format_date("2026-12-23 13:05:09",'
        ' "YYYY年MM月DD日（W） HH:mm:ss");'
        'say format_date("2026-01-02", "DD/MM/YYYY");',
        capsys,
    )

    assert out == (
        "AURORA: 2026年12月23日（水） 13:05:09\n"
        "AURORA: 02/01/2026\n"
    )


def test_format_date_keeps_other_text(capsys):
    out = _run(
        'say format_date("2026-12-23", "締め切りは MM/DD です");',
        capsys,
    )

    assert out == "AURORA: 締め切りは 12/23 です\n"


def test_format_date_pattern_must_be_string(capsys):
    with pytest.raises(
        RuntimeError, match="format_date に渡せるのは文字列だけです"
    ):
        _run('say format_date("2026-12-23", 1);', capsys)


# 📌 既存の流儀との組み合わせ
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe today() { serve \"いつも\"; } say today();",
        capsys,
    )

    assert out == "AURORA: いつも\n"


def test_date_error_can_be_rescued(capsys):
    out = _run(
        'try { say date(2026, 2, 30); }'
        ' rescue problem { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


def test_dates_compare_with_equality_and_difference(capsys):
    out = _run(
        'say today() == "2026-12-23";'
        "say days_between(today(), date(2027, 1, 1)) > 0;",
        capsys,
    )

    # 📅 前後は days_between の符号で比べる（文字列の大小比較は
    # 言語の既存規則どおりエラー）。
    assert out == "AURORA: true\nAURORA: true\n"


def test_repl_can_use_date_builtins(capsys):
    out = _run_repl('weekday("2026-12-23")\n:quit\n', capsys)

    assert "水曜日" in out


def test_cli_runs_date_example(tmp_path):
    program = tmp_path / "when.asl"
    program.write_text(
        'say format_date(date(2026, 12, 23), "YYYY/MM/DD（W）");\n',
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "AURORA: 2026/12/23（水）\n"
    assert result.stderr == ""
