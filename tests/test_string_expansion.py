"""Phase 24 文字列の拡充（繰り返し・埋め・行分割）のテスト（#24）。

repeat_text / pad_left / pad_right / pad_center / split_lines を、
上限・形の違う指定の日本語エラー・同名レシピ優先と合わせて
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


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 繰り返し
def test_repeat_text_repeats_string(capsys):
    out = _run(
        'say repeat_text("-", 5);'
        'say repeat_text("卵", 3);'
        'say repeat_text("ab", 0);'
        'say repeat_text("", 100);'
        'say repeat_text("x", 3.0);',
        capsys,
    )

    assert out == "AURORA: -----\nAURORA: 卵卵卵\nAURORA: \nAURORA: \nAURORA: xxx\n"


def test_repeat_text_at_limit_is_allowed(capsys):
    out = _run(
        'say count(repeat_text("ab", 500000));'
        'say count(repeat_text("", 100000000));',
        capsys,
    )

    assert out == "AURORA: 1000000\nAURORA: 0\n"


# 📌 左右と中央への埋め
def test_pad_left_and_right_with_default_fill(capsys):
    out = _run(
        'say "[" + pad_left("卵", 3) + "]";'
        'say "[" + pad_right("卵", 3) + "]";'
        'say pad_left("7", 3, "0");'
        'say pad_right("卵", 4, "・");',
        capsys,
    )

    assert out == "AURORA: [  卵]\nAURORA: [卵  ]\nAURORA: 007\nAURORA: 卵・・・\n"


def test_pad_center_puts_extra_on_right(capsys):
    out = _run(
        'say pad_center("献立", 6, "=");'
        'say pad_center("卵", 4, "-");'
        'say "[" + pad_center("卵", 3) + "]";',
        capsys,
    )

    assert out == "AURORA: ==献立==\nAURORA: -卵--\nAURORA: [ 卵 ]\n"


def test_pad_keeps_longer_text_and_counts_characters(capsys):
    out = _run(
        'say pad_left("オーロラ", 2, "*");'
        'say pad_right("卵", 1, "*");'
        'say pad_center("", 3, "🍅");'
        'say count(pad_left("卵", 1000000));',
        capsys,
    )

    assert out == "AURORA: オーロラ\nAURORA: 卵\nAURORA: 🍅🍅🍅\nAURORA: 1000000\n"


# 📌 行への分割
def test_split_lines_splits_on_newlines(capsys):
    out = _run(
        'say split_lines("卵\n牛乳\n小麦粉");'
        'say split_lines("卵\n牛乳\n");'
        'say split_lines("卵");'
        'say split_lines("");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["卵"]\n'
        "AURORA: []\n"
    )


def test_split_lines_keeps_blank_lines(capsys):
    out = _run(
        'say split_lines("卵\n\n牛乳\n\n");'
        'say split_lines("\n");'
        'say count(split_lines("卵\n\n牛乳"));',
        capsys,
    )

    assert out == 'AURORA: ["卵", "", "牛乳", ""]\nAURORA: [""]\nAURORA: 3\n'


def test_split_lines_accepts_crlf_and_cr(capsys):
    # 🔤 文字列リテラルにはエスケープがないため、改行そのものを
    # 含む文字列を変数へ入れてから渡す形で確かめる。
    out = _run(
        'add memo = "卵\r\n牛乳\r小麦粉\n砂糖\r\n";'
        "say split_lines(memo);"
        'say join(split_lines(memo), "と");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "小麦粉", "砂糖"]\n'
        "AURORA: 卵と牛乳と小麦粉と砂糖\n"
    )


def test_user_recipe_shadows_string_expansion_builtins(capsys):
    out = _run(
        'recipe repeat_text(text, times) { serve "上書き"; }'
        'recipe pad_left(text, width) { serve "左"; }'
        'recipe pad_right(text, width) { serve "右"; }'
        'recipe pad_center(text, width) { serve "中央"; }'
        'recipe split_lines(text) { serve "行"; }'
        'say repeat_text("a", 2);'
        'say pad_left("a", 2);'
        'say pad_right("a", 2);'
        'say pad_center("a", 2);'
        'say split_lines("a");',
        capsys,
    )

    assert out == (
        "AURORA: 上書き\nAURORA: 左\nAURORA: 右\n"
        "AURORA: 中央\nAURORA: 行\n"
    )


def test_string_expansion_errors_can_be_rescued(capsys):
    out = _run(
        'try { say repeat_text("卵", -1); } '
        'rescue problem { say problem; }'
        'say "続けられます";',
        capsys,
    )

    assert out == (
        "AURORA: line 1: repeat_text の回数は 0 以上で書いてください\n"
        "AURORA: 続けられます\n"
    )


# 📌 日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say repeat_text(1, 2);", "repeat_text に渡せるのは文字列だけです"),
        ('say repeat_text("a", -1);', "repeat_text の回数は 0 以上で"),
        ('say repeat_text("a", 1.5);', "repeat_text の回数は整数で"),
        ('say repeat_text("a", "2");', "repeat_text の回数は数値で"),
        ('say repeat_text("a", true);', "repeat_text の回数は数値で"),
        (
            'say repeat_text("ab", 500001);',
            "repeat_text の結果は 1000000 文字までです",
        ),
        (
            'say repeat_text("a", 1000001);',
            "repeat_text の結果は 1000000 文字までです",
        ),
        ('say repeat_text("a");', "repeat_text の引数は 2 個ですが"),
        ('say repeat_text("a", 1, 2);', "repeat_text の引数は 2 個ですが"),
        ("say pad_left(1, 3);", "pad_left に渡せるのは文字列だけです"),
        ('say pad_left("a", -1);', "pad_left の幅は 0 以上で"),
        ('say pad_left("a", 1.5);', "pad_left の幅は整数で"),
        ('say pad_right("a", "3");', "pad_right の幅は数値で"),
        ('say pad_center("a", true);', "pad_center の幅は数値で"),
        (
            'say pad_left("a", 1000001);',
            "pad_left の幅は 1000000 までです",
        ),
        (
            'say pad_right("a", 1000001);',
            "pad_right の幅は 1000000 までです",
        ),
        (
            'say pad_center("a", 1000001);',
            "pad_center の幅は 1000000 までです",
        ),
        (
            'say pad_left("a", 3, "");',
            "pad_left の埋める文字は 1 文字で",
        ),
        (
            'say pad_right("a", 3, "ab");',
            "pad_right の埋める文字は 1 文字で",
        ),
        (
            'say pad_center("a", 3, 1);',
            "pad_center の埋める文字は文字列で",
        ),
        ('say pad_left("a");', "pad_left の引数は 2 個か 3 個ですが"),
        (
            'say pad_right("a", 3, "-", 1);',
            "pad_right の引数は 2 個か 3 個ですが",
        ),
        ("say split_lines(1);", "split_lines に渡せるのは文字列だけです"),
        ("say split_lines([1]);", "split_lines に渡せるのは文字列だけです"),
        ("say split_lines();", "split_lines の引数は 1 個ですが"),
        ('say split_lines("a", "b");', "split_lines の引数は 1 個ですが"),
    ],
)
def test_string_expansion_errors_are_japanese_with_line(source, message):
    with pytest.raises(RuntimeError, match="line 1: "):
        Evaluator().evaluate(_parse(source))
    try:
        Evaluator().evaluate(_parse(source))
    except RuntimeError as error:
        assert message in str(error)


# 📌 対話モードと E2E
def test_repl_string_expansion_builtins(capsys):
    out = _run_repl(
        'repeat_text("-", 3)\n'
        'pad_left("7", 3, "0")\n'
        'split_lines("卵\n牛乳")\n'
        ":help\n"
        ":quit",
        capsys,
    )

    assert "---" in out
    assert "007" in out
    assert "repeat_text" in out
    assert "split_lines" in out


def test_e2e_string_expansion_program(tmp_path):
    program = tmp_path / "labels.asl"
    program.write_text(
        'say pad_center("献立", 6, "=");\n'
        'add memo = "卵\n牛乳\n";\n'
        "say split_lines(memo);\n",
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
    assert result.stdout == 'AURORA: ==献立==\nAURORA: ["卵", "牛乳"]\n'
    assert result.stderr == ""


def test_e2e_string_expansion_error_has_no_traceback(tmp_path):
    program = tmp_path / "bad.asl"
    program.write_text('say pad_left("卵", 3, "ab");\n', encoding="utf-8")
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
    assert "pad_left の埋める文字は 1 文字で" in result.stderr
    assert "Traceback" not in result.stderr
