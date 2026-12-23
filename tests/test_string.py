"""Phase 5 文字列操作と数値変換のテスト（#5）。

組み込みレシピ（number / text / contains / replace / slice / trim /
upper / lower / split / join）と count の文字列対応、文字列への
添字アクセス（読み取り専用）と、学習者に向けた日本語エラーを、
字句解析から評価まで通して確認する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys, answers: list[str] | None = None) -> str:
    remaining = iter(answers or [])
    Evaluator(input_fn=lambda prompt: next(remaining)).evaluate(
        _parse(source)
    )
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 数値への変換
def test_number_converts_integer_and_decimal(capsys):
    out = _run(
        'say number("42"); say number("2.5"); say number("-3");'
        'say number("+7"); say number(".5"); say number(" 12 ");',
        capsys,
    )

    assert out == (
        "AURORA: 42\nAURORA: 2.5\nAURORA: -3\n"
        "AURORA: 7\nAURORA: 0.5\nAURORA: 12\n"
    )


def test_number_of_ask_input_can_be_calculated(capsys):
    out = _run(
        'add eggs = number(ask "卵は何個？ "); say eggs * 50;',
        capsys,
        answers=["3"],
    )

    assert out == "AURORA: 150\n"


def test_number_passes_numbers_through(capsys):
    assert _run("say number(2.5);", capsys) == "AURORA: 2.5\n"


# 📌 文字列への変換
def test_text_uses_display_form(capsys):
    out = _run(
        'say text(2.5) + "g"; say text(true); say text([1, "卵"]);'
        'say text("そのまま");',
        capsys,
    )

    assert out == 'AURORA: 2.5g\nAURORA: true\nAURORA: [1, "卵"]\nAURORA: そのまま\n'


# 📌 文字列の基本操作
def test_count_counts_characters(capsys):
    out = _run('say count("オーロラ"); say count("");', capsys)

    assert out == "AURORA: 4\nAURORA: 0\n"


def test_trim_upper_lower(capsys):
    out = _run(
        'say trim("  Aurora  "); say upper("Aurora"); say lower("Aurora");',
        capsys,
    )

    assert out == "AURORA: Aurora\nAURORA: AURORA\nAURORA: aurora\n"


def test_contains_and_replace(capsys):
    out = _run(
        'say contains("オーロラソース", "ソース");'
        'say contains("オーロラ", "マヨ");'
        'say replace("卵と卵", "卵", "牛乳");',
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\nAURORA: 牛乳と牛乳\n"


def test_slice_takes_part_without_end(capsys):
    out = _run(
        'say slice("オーロラソース", 0, 4);'
        'say slice("オーロラ", 1, 3);'
        'say slice("オーロラ", 2, 2);'
        'say slice("オーロラ", 0, 4);',
        capsys,
    )

    assert out == "AURORA: オーロラ\nAURORA: ーロ\nAURORA: \nAURORA: オーロラ\n"


def test_split_and_join_round_trip(capsys):
    out = _run(
        'add items = split("卵,牛乳,小麦粉", ",");'
        "say items;"
        'say join(items, "と");'
        'say join([1, true], "-");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: 卵と牛乳と小麦粉\n"
        "AURORA: 1-true\n"
    )


def test_split_keeps_empty_pieces(capsys):
    assert _run('say split("a,,b", ",");', capsys) == (
        'AURORA: ["a", "", "b"]\n'
    )


def test_user_recipe_shadows_string_builtin(capsys):
    out = _run(
        'recipe upper(text) { serve "上書き"; } say upper("a");', capsys
    )

    assert out == "AURORA: 上書き\n"


# 📌 文字列への添字アクセス
def test_string_index_reads_one_character(capsys):
    out = _run(
        'add sauce = "オーロラ"; say sauce[0]; say "abc"[2];'
        "say sauce[count(sauce) - 1];",
        capsys,
    )

    assert out == "AURORA: オ\nAURORA: c\nAURORA: ラ\n"


def test_string_index_assign_is_rejected_before_asking():
    evaluator = Evaluator(
        input_fn=lambda prompt: pytest.fail("ask が実行された")
    )
    with pytest.raises(RuntimeError, match="文字列の文字は書き換えられません"):
        evaluator.evaluate(_parse('add s = "abc"; s[0] = ask "値？";'))


# 📌 日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say number("abc");', "'abc' を数値に変換できません"),
        ('say number("");', "を数値に変換できません"),
        ('say number("1,000");', "を数値に変換できません"),
        ('say number("1e3");', "を数値に変換できません"),
        ('say number("inf");', "を数値に変換できません"),
        ("say number(true);", "number に渡せるのは文字列か数値だけです"),
        ("say number([1]);", "number に渡せるのは文字列か数値だけです"),
        ('say number("' + "9" * 5000 + '");', "数値が大きすぎます"),
        ('say number("' + "9" * 400 + '.0");', "数値が大きすぎます"),
        ("say number();", "number の引数は 1 個ですが、0 個渡されています"),
        ('say text("a", "b");', "text の引数は 1 個ですが、2 個渡されています"),
        ("say trim(1);", "trim に渡せるのは文字列だけです"),
        ("say upper([1]);", "upper に渡せるのは文字列だけです"),
        ("say lower(true);", "lower に渡せるのは文字列だけです"),
        ('say contains("abc", 1);', "contains に渡せるのは文字列だけです"),
        ('say replace("abc", "", "x");', "replace の探す文字列は空にできません"),
        ('say replace("abc", "a", 1);', "replace に渡せるのは文字列だけです"),
        ('say slice("abc", 2, 1);', "slice の開始位置は終了位置以下で"),
        ('say slice("abc", 0, 4);', "slice の終了位置 4 は範囲外です"),
        ('say slice("abc", -1, 2);', "slice の開始位置は 0 以上で"),
        ('say slice("abc", 0.5, 2);', "slice の開始位置は整数で"),
        ('say slice("abc", "0", 2);', "slice の開始位置は数値で"),
        ('say slice("abc", 0, true);', "slice の終了位置は数値で"),
        ('say split("a,b", "");', "split の区切りは空にできません"),
        ('say split("a,b", 1);', "split に渡せるのは文字列だけです"),
        ('say join("abc", ",");', "join に渡せるのはリストだけです"),
        ("say join([1], 2);", "join に渡せるのは文字列だけです"),
        ('add s = "abc"; say s[3];', "添字 3 は範囲外です（文字は 3 文字です）"),
        ('add s = "abc"; s[0] = "x";', "文字列の文字は書き換えられません"),
        ("say count(true);", "count に渡せるのはリストか文字列か辞書だけです"),
    ],
)
def test_string_errors_are_japanese_with_line(source, message):
    with pytest.raises(RuntimeError, match="line 1: "):
        Evaluator().evaluate(_parse(source))
    try:
        Evaluator().evaluate(_parse(source))
    except RuntimeError as error:
        assert message in str(error)


# 📌 対話モードと E2E
def test_repl_string_builtins(capsys):
    out = _run_repl('number("21") * 2\nupper("aurora")\n:quit', capsys)

    assert "42" in out
    assert "AURORA" in out


def test_e2e_string_program(tmp_path):
    program = tmp_path / "string.asl"
    program.write_text(
        'add eggs = number(ask "卵は何個？ ");\nsay eggs * 50;\n',
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env=env,
        input="4\n",
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "卵は何個？ AURORA: 200\n"
    assert result.stderr == ""


def test_e2e_number_error_has_no_traceback(tmp_path):
    program = tmp_path / "bad.asl"
    program.write_text('say number("たくさん");\n', encoding="utf-8")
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

    assert result.returncode == 1
    assert "を数値に変換できません" in result.stderr
    assert "Traceback" not in result.stderr
