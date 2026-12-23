"""Phase 33 文字列の拡充 2 のテスト（#33）。

starts_with / ends_with / count_text / find_text / take_text /
drop_text / split_words / wrap_text を、上限・形の違う指定の
日本語エラー・同名レシピ優先と合わせて字句解析から評価まで
通して確認する。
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


# 📌 先頭・末尾の確認
def test_starts_with_and_ends_with(capsys):
    out = _run(
        'say starts_with("卵と牛乳", "卵");'
        'say starts_with("卵と牛乳", "牛乳");'
        'say ends_with("卵と牛乳", "牛乳");'
        'say ends_with("卵と牛乳", "卵");'
        'say starts_with("卵", "卵と牛乳");'
        'say ends_with("", "卵");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: false\nAURORA: false\nAURORA: false\n"
    )


def test_starts_with_and_ends_with_empty_part(capsys):
    out = _run(
        'say starts_with("卵", "");'
        'say ends_with("卵", "");'
        'say starts_with("", "");'
        'say ends_with("", "");',
        capsys,
    )

    assert out == "AURORA: true\n" * 4


# 📌 出現回数と位置
def test_count_text_counts_non_overlapping(capsys):
    out = _run(
        'say count_text("卵と牛乳と卵", "卵");'
        'say count_text("aaa", "aa");'
        'say count_text("aaaa", "aa");'
        'say count_text("卵", "牛乳");'
        'say count_text("", "卵");',
        capsys,
    )

    assert out == (
        "AURORA: 2\nAURORA: 1\nAURORA: 2\n"
        "AURORA: 0\nAURORA: 0\n"
    )


def test_find_text_returns_first_index_or_minus_one(capsys):
    out = _run(
        'say find_text("卵と牛乳と卵", "牛乳");'
        'say find_text("卵と牛乳と卵", "卵");'
        'say find_text("卵", "牛乳");'
        'say find_text("", "卵");'
        'say slice("卵と牛乳", find_text("卵と牛乳", "牛"), 4);',
        capsys,
    )

    assert out == (
        "AURORA: 2\nAURORA: 0\nAURORA: -1\n"
        "AURORA: -1\nAURORA: 牛乳\n"
    )


# 📌 先頭からの切り取り
def test_take_text_and_drop_text(capsys):
    out = _run(
        'say take_text("卵と牛乳", 3);'
        'say drop_text("卵と牛乳", 3);'
        'say take_text("卵と牛乳", 0);'
        'say drop_text("卵と牛乳", 0);'
        'say take_text("卵", 2.0);',
        capsys,
    )

    assert out == (
        "AURORA: 卵と牛\nAURORA: 乳\nAURORA: \n"
        "AURORA: 卵と牛乳\nAURORA: 卵\n"
    )


def test_take_text_and_drop_text_clamp_to_length(capsys):
    out = _run(
        'say take_text("卵", 100);'
        'say drop_text("卵", 100);'
        'say take_text("", 5);'
        'say drop_text("", 5);',
        capsys,
    )

    assert out == "AURORA: 卵\nAURORA: \nAURORA: \nAURORA: \n"


# 📌 単語への分割
def test_split_words_splits_on_whitespace_runs(capsys):
    out = _run(
        'say split_words("卵  牛乳　小麦粉");'
        'say split_words("  卵 牛乳  ");'
        'say split_words("卵");'
        'say split_words("");'
        'say split_words("   ");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["卵"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
    )


def test_split_words_splits_on_tabs_and_newlines(capsys):
    out = _run(
        'say split_words("卵\t牛乳\n小麦粉");',
        capsys,
    )

    assert out == 'AURORA: ["卵", "牛乳", "小麦粉"]\n'


# 📌 折り返し
def test_wrap_text_wraps_at_word_boundaries(capsys):
    out = _run(
        'say wrap_text("卵 牛乳 小麦粉 砂糖", 5);'
        'say wrap_text("卵 牛乳", 5);'
        'say wrap_text("卵", 5);'
        'say wrap_text("", 5);'
        'say wrap_text("卵", 1);',
        capsys,
    )

    assert out == (
        'AURORA: ["卵 牛乳", "小麦粉", "砂糖"]\n'
        'AURORA: ["卵 牛乳"]\n'
        'AURORA: ["卵"]\n'
        "AURORA: []\n"
        'AURORA: ["卵"]\n'
    )


def test_wrap_text_breaks_long_words_by_characters(capsys):
    out = _run(
        'say wrap_text("今日の献立は卵と牛乳を使います", 6);'
        'say wrap_text("abcdefghij kl", 4);'
        'say wrap_text("卵 abcdefgh", 4);',
        capsys,
    )

    assert out == (
        'AURORA: ["今日の献立は", "卵と牛乳を使", "います"]\n'
        'AURORA: ["abcd", "efgh", "ij", "kl"]\n'
        'AURORA: ["卵", "abcd", "efgh"]\n'
    )


def test_wrap_text_keeps_paragraphs_and_blank_lines(capsys):
    out = _run(
        'say wrap_text("卵 牛乳\n\n小麦粉 砂糖\n", 3);'
        'say wrap_text("卵\r\n牛乳", 10);'
        'say wrap_text("   ", 3);',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "", "小麦粉", "砂糖"]\n'
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: [""]\n'
    )


def test_wrap_text_collapses_whitespace(capsys):
    out = _run(
        'say wrap_text("卵   牛乳", 10);'
        'say wrap_text("卵", 1000000);'
        'say wrap_text("卵", 3.0);',
        capsys,
    )

    assert out == (
        'AURORA: ["卵 牛乳"]\nAURORA: ["卵"]\nAURORA: ["卵"]\n'
    )


# 📌 同名レシピ優先
def test_user_recipe_shadows_string_expansion2_builtins(capsys):
    out = _run(
        'recipe starts_with(text, part) { serve "先頭"; }'
        'recipe ends_with(text, part) { serve "末尾"; }'
        'recipe count_text(text, part) { serve "回数"; }'
        'recipe find_text(text, part) { serve "位置"; }'
        'recipe take_text(text, count) { serve "取る"; }'
        'recipe drop_text(text, count) { serve "落とす"; }'
        'recipe split_words(text) { serve "単語"; }'
        'recipe wrap_text(text, width) { serve "折る"; }'
        'say starts_with("a", "a");'
        'say ends_with("a", "a");'
        'say count_text("a", "a");'
        'say find_text("a", "a");'
        'say take_text("a", 1);'
        'say drop_text("a", 1);'
        'say split_words("a");'
        'say wrap_text("a", 1);',
        capsys,
    )

    assert out == (
        "AURORA: 先頭\nAURORA: 末尾\nAURORA: 回数\n"
        "AURORA: 位置\nAURORA: 取る\nAURORA: 落とす\n"
        "AURORA: 単語\nAURORA: 折る\n"
    )


def test_string_expansion2_errors_can_be_rescued(capsys):
    out = _run(
        'try { say wrap_text("卵", 0); } '
        'rescue problem { say problem; }'
        'say "続けられます";',
        capsys,
    )

    assert out == (
        "AURORA: line 1: wrap_text の幅は 1 以上で書いてください\n"
        "AURORA: 続けられます\n"
    )


# 📌 日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say count_text("卵", "");',
            "count_text の探す文字列は空にできません",
        ),
        (
            'say find_text("卵", "");',
            "find_text の探す文字列は空にできません",
        ),
        (
            'say take_text("卵", -1);',
            "take_text の文字数は 0 以上で書いてください",
        ),
        (
            'say drop_text("卵", -1);',
            "drop_text の文字数は 0 以上で書いてください",
        ),
        (
            'say take_text("卵", 1.5);',
            "take_text の文字数は整数で書いてください",
        ),
        (
            'say drop_text("卵", "1");',
            "drop_text の文字数は数値で書いてください",
        ),
        (
            'say take_text("卵", true);',
            "take_text の文字数は数値で書いてください",
        ),
        (
            'say wrap_text("卵", 0);',
            "wrap_text の幅は 1 以上で書いてください",
        ),
        (
            'say wrap_text("卵", -3);',
            "wrap_text の幅は 1 以上で書いてください",
        ),
        (
            'say wrap_text("卵", 2.5);',
            "wrap_text の幅は整数で書いてください",
        ),
        (
            'say wrap_text("卵", 1000001);',
            "wrap_text の幅は 1000000 までです",
        ),
        (
            'say starts_with(1, "卵");',
            "starts_with に渡せるのは文字列だけです",
        ),
        (
            'say starts_with("卵", 1);',
            "starts_with に渡せるのは文字列だけです",
        ),
        (
            'say ends_with("卵", true);',
            "ends_with に渡せるのは文字列だけです",
        ),
        (
            'say count_text(["卵"], "卵");',
            "count_text に渡せるのは文字列だけです",
        ),
        (
            'say find_text("卵", 1);',
            "find_text に渡せるのは文字列だけです",
        ),
        (
            'say split_words(1);',
            "split_words に渡せるのは文字列だけです",
        ),
        (
            'say wrap_text(1, 3);',
            "wrap_text に渡せるのは文字列だけです",
        ),
        (
            'say starts_with("卵");',
            "starts_with の引数は 2 個ですが、1 個渡されています",
        ),
        (
            'say split_words("卵", "牛乳");',
            "split_words の引数は 1 個ですが、2 個渡されています",
        ),
        (
            'say wrap_text("卵", 3, 4);',
            "wrap_text の引数は 2 個ですが、3 個渡されています",
        ),
    ],
)
def test_string_expansion2_errors_are_japanese(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(source, capsys)


# 📌 対話モードと E2E
def test_repl_string_expansion2_and_help(capsys):
    out = _run_repl(
        'say wrap_text("卵 牛乳 小麦粉", 5);\n'
        ":help\n"
        ":quit",
        capsys,
    )

    assert '["卵 牛乳", "小麦粉"]' in out
    assert "starts_with" in out
    assert "wrap_text" in out


def test_e2e_string_expansion2_program(tmp_path):
    program = tmp_path / "notes.asl"
    program.write_text(
        'say count_text("卵と卵", "卵");\n'
        'say split_words("卵 牛乳");\n'
        'say wrap_text("今日の献立は卵です", 4);\n',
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
    assert result.stdout == (
        "AURORA: 2\n"
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["今日の献", "立は卵で", "す"]\n'
    )
    assert result.stderr == ""


def test_e2e_string_expansion2_error_has_no_traceback(tmp_path):
    program = tmp_path / "bad.asl"
    program.write_text('say count_text("卵", "");\n', encoding="utf-8")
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
    assert "count_text の探す文字列は空にできません" in result.stderr
    assert "Traceback" not in result.stderr
