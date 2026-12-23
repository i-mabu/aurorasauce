"""Phase 49 文字列の拡充 4 のテスト（#49）。

is_blank / is_digits / is_letters / is_palindrome /
capitalize_text / title_case / swap_case / reverse_text /
collapse_spaces / truncate_text / ensure_prefix /
ensure_suffix を、字句解析から評価・CLI・対話モードまで
通して確認する。
"""

import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _error(source: str) -> str:
    with pytest.raises(RuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    return str(caught.value)


# 📌 判定（is_blank / is_digits / is_letters / is_palindrome）
def test_string_predicates(capsys):
    out = _run(
        'say is_blank("");'
        'say is_blank(" 　\t");'
        'say is_blank("卵");'
        'say is_digits("123");'
        'say is_digits("１２３");'
        'say is_digits("12a");'
        'say is_digits("");'
        'say is_digits("-12");'
        'say is_letters("卵とmilk");'
        'say is_letters("卵1");'
        'say is_letters("");'
        'say is_palindrome("しんぶんし");'
        'say is_palindrome("卵と牛乳");'
        'say is_palindrome("");'
        'say is_palindrome("卵");'
        'say is_palindrome("Aa");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 大文字・小文字と逆順の変換
def test_case_and_reverse_conversions(capsys):
    out = _run(
        'say capitalize_text("milk");'
        'say capitalize_text("mILK");'
        'say capitalize_text("");'
        'say capitalize_text("卵");'
        'say title_case("egg and MILK");'
        'say title_case("  egg   milk  ");'
        'say title_case("");'
        'say swap_case("Egg MILK");'
        'say reverse_text("卵と牛乳");'
        'say reverse_text("");',
        capsys,
    )

    assert out == (
        "AURORA: Milk\n"
        "AURORA: MILK\n"
        "AURORA: \n"
        "AURORA: 卵\n"
        "AURORA: Egg And Milk\n"
        "AURORA:   Egg   Milk  \n"
        "AURORA: \n"
        "AURORA: eGG milk\n"
        "AURORA: 乳牛と卵\n"
        "AURORA: \n"
    )


# 📌 空白の整形（collapse_spaces）
def test_collapse_spaces(capsys):
    out = _run(
        'say collapse_spaces("  卵   と　牛乳  ");'
        'say collapse_spaces("卵");'
        'say collapse_spaces("");'
        'say collapse_spaces(" 　");'
        'add memo = "卵\n牛乳";'
        "say collapse_spaces(memo);",
        capsys,
    )

    assert out == (
        "AURORA: 卵 と 牛乳\n"
        "AURORA: 卵\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: 卵 牛乳\n"
    )


# 📌 切り詰め（truncate_text）
def test_truncate_text(capsys):
    out = _run(
        'say truncate_text("小麦粉と砂糖と牛乳", 6);'
        'say truncate_text("卵", 6);'
        'say truncate_text("小麦粉", 3);'
        'say truncate_text("小麦粉と砂糖", 5, "...");'
        'say truncate_text("小麦粉と砂糖", 3, "");'
        'say truncate_text("小麦粉", 0, "");'
        'say truncate_text("小麦粉", 1);'
        'say truncate_text("", 0);'
        'say truncate_text("小麦粉", 2.0);',
        capsys,
    )

    assert out == (
        "AURORA: 小麦粉と砂…\n"
        "AURORA: 卵\n"
        "AURORA: 小麦粉\n"
        "AURORA: 小麦...\n"
        "AURORA: 小麦粉\n"
        "AURORA: \n"
        "AURORA: …\n"
        "AURORA: \n"
        "AURORA: 小…\n"
    )


# 📌 先頭・末尾の保証（ensure_prefix / ensure_suffix）
def test_ensure_prefix_and_suffix(capsys):
    out = _run(
        'say ensure_prefix("卵", "材料: ");'
        'say ensure_prefix("材料: 卵", "材料: ");'
        'say ensure_prefix("卵", "");'
        'say ensure_prefix("", "材料: ");'
        'say ensure_suffix("卵", "です");'
        'say ensure_suffix("卵です", "です");'
        'say ensure_suffix("卵", "");'
        'say ensure_suffix("", "です");',
        capsys,
    )

    assert out == (
        "AURORA: 材料: 卵\n"
        "AURORA: 材料: 卵\n"
        "AURORA: 卵\n"
        "AURORA: 材料: \n"
        "AURORA: 卵です\n"
        "AURORA: 卵です\n"
        "AURORA: 卵\n"
        "AURORA: です\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say is_blank(1);",
            "is_blank に渡せるのは文字列だけです",
        ),
        (
            "say is_digits(true);",
            "is_digits に渡せるのは文字列だけです",
        ),
        (
            'say capitalize_text(["卵"]);',
            "capitalize_text に渡せるのは文字列だけです",
        ),
        (
            "say reverse_text();",
            "reverse_text の引数は 1 個ですが、0 個渡されています",
        ),
        (
            'say collapse_spaces("卵", "牛乳");',
            "collapse_spaces の引数は 1 個ですが、2 個渡されています",
        ),
        (
            'say truncate_text("卵", -1);',
            "truncate_text の文字数は 0 以上で書いてください",
        ),
        (
            'say truncate_text("卵", 1.5);',
            "truncate_text の文字数は整数で書いてください",
        ),
        (
            'say truncate_text("卵", "2");',
            "truncate_text の文字数は数値で書いてください",
        ),
        (
            'say truncate_text("小麦粉", 1000001);',
            "truncate_text の文字数は 1000000 までです",
        ),
        (
            'say truncate_text("小麦粉", 2, "...");',
            "truncate_text の文字数は省略記号の長さ以上で"
            "書いてください",
        ),
        (
            'say truncate_text("小麦粉", 2, 1);',
            "truncate_text に渡せるのは文字列だけです",
        ),
        (
            'say ensure_prefix("卵", 1);',
            "ensure_prefix に渡せるのは文字列だけです",
        ),
        (
            'say ensure_suffix(1, "です");',
            "ensure_suffix に渡せるのは文字列だけです",
        ),
        (
            'say ensure_prefix(repeat_text("卵", 1000000), "材");',
            "ensure_prefix の結果は 1000000 文字までです",
        ),
        (
            'say ensure_suffix(repeat_text("卵", 1000000), "材");',
            "ensure_suffix の結果は 1000000 文字までです",
        ),
    ],
)
def test_string_expansion4_errors(source, message):
    assert message in _error(source)


def test_string_expansion4_error_has_line_and_is_rescuable(capsys):
    out = _run(
        "try {\n"
        '  say truncate_text("小麦粉", -1);\n'
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == (
        "AURORA: line 2: truncate_text の文字数は "
        "0 以上で書いてください\n"
    )


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe is_blank(text) { serve "自前"; }'
        ' recipe title_case(text) { serve "自前"; }'
        ' recipe truncate_text(text, length) { serve "自前"; }'
        ' recipe ensure_prefix(text, part) { serve "自前"; }'
        ' say is_blank("卵");'
        ' say title_case("egg");'
        ' say truncate_text("卵", 1);'
        ' say ensure_prefix("卵", "材料: ");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 4


# 📌 CLI と対話モード
def test_cli_runs_nameplates_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "nameplates.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 省略記号より短くはできません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion4(capsys):
    lines = iter(
        [
            ":help",
            'is_digits("123")',
            'title_case("egg milk")',
            'truncate_text("小麦粉と砂糖", 4)',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "is_blank" in out
    assert "ensure_suffix" in out
    assert out.endswith("true\nEgg Milk\n小麦粉…\n")
