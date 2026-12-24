"""Phase 93 文字列の拡充 8 のテスト（#93）。

starts_with_any / ends_with_any / first_unique_char /
last_unique_char / alternating_case / rot13_text / caesar_shift /
mask_text / remove_empty_lines / sort_lines / unique_lines /
is_pangram / is_isogram を、字句解析から評価・CLI・対話モード
まで通して確認する。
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


# 📌 候補リストによる先頭・末尾の判定
def test_starts_and_ends_with_any(capsys):
    out = _run(
        'say starts_with_any("卵焼き", ["牛乳", "卵"]);'
        'say starts_with_any("卵焼き", ["牛乳", "砂糖"]);'
        'say starts_with_any("卵焼き", []);'
        'say ends_with_any("卵焼き", ["焼き", "煮"]);'
        'say ends_with_any("卵焼き", ["煮", "蒸し"]);'
        'say ends_with_any("", ["卵"]);',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 1 回だけ現れる文字
def test_unique_char(capsys):
    out = _run(
        'say first_unique_char("たまごた");'
        'say last_unique_char("たまごた");'
        'say first_unique_char("ああ");'
        'say last_unique_char("");'
        'say first_unique_char("aAb");',
        capsys,
    )

    assert out == (
        "AURORA: ま\n"
        "AURORA: ご\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: a\n"
    )


# 📌 交互の大文字小文字とずらし
def test_alternating_and_shift(capsys):
    out = _run(
        'say alternating_case("egg milk");'
        'say alternating_case("Egg2Milk!");'
        'say alternating_case("卵 egg");'
        'say alternating_case("");'
        'say rot13_text("Hello, Aurora!");'
        'say rot13_text(rot13_text("Hello, Aurora!"));'
        'say caesar_shift("abc XYZ", 3);'
        'say caesar_shift("def ABC", -3);'
        'say caesar_shift("egg 卵", 26);'
        'say caesar_shift("egg", 29);',
        capsys,
    )

    assert out == (
        "AURORA: eGg MiLk\n"
        "AURORA: eGg2MiLk!\n"
        "AURORA: 卵 EgG\n"
        "AURORA: \n"
        "AURORA: Uryyb, Nheben!\n"
        "AURORA: Hello, Aurora!\n"
        "AURORA: def ABC\n"
        "AURORA: abc XYZ\n"
        "AURORA: egg 卵\n"
        "AURORA: hjj\n"
    )


# 📌 伏せ字
def test_mask_text(capsys):
    out = _run(
        'say mask_text("09012345678");'
        'say mask_text("09012345678", 3);'
        'say mask_text("09012345678", 0);'
        'say mask_text("ab", 1);'
        'say mask_text("abc", 1);'
        'say mask_text("");',
        capsys,
    )

    assert out == (
        "AURORA: 0*********8\n"
        "AURORA: 090*****678\n"
        "AURORA: ***********\n"
        "AURORA: **\n"
        "AURORA: a*c\n"
        "AURORA: \n"
    )


# 📌 行の整理
def test_line_cleanup(capsys):
    out = _run(
        'add memo = join_lines(["牛乳", "", "卵", "牛乳", "  ", "砂糖"]);'
        "say remove_empty_lines(memo);"
        'say sort_lines(join_lines(["milk", "egg", "sugar"]));'
        "say unique_lines(memo);"
        'say remove_empty_lines("");'
        'say sort_lines("卵");'
        'say unique_lines(join_lines(["卵", "卵"]));',
        capsys,
    )

    assert out == (
        "AURORA: 牛乳\n卵\n牛乳\n砂糖\n"
        "AURORA: egg\nmilk\nsugar\n"
        "AURORA: 牛乳\n\n卵\n  \n砂糖\n"
        "AURORA: \n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
    )


# 📌 パングラムとアイソグラム
def test_pangram_and_isogram(capsys):
    out = _run(
        'say is_pangram("The quick brown fox jumps over the lazy dog");'
        'say is_pangram("abcdefghijklmnopqrstuvwxyz");'
        'say is_pangram("abcdefghijklmnopqrstuvwxy");'
        'say is_pangram("");'
        'say is_isogram("dialog");'
        'say is_isogram("egg");'
        'say is_isogram("Aa");'
        'say is_isogram("卵と牛乳");'
        'say is_isogram("");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
    )


# 📌 形の違う入力のエラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say starts_with_any("卵", [""]);',
            "starts_with_any の候補は空でない文字列のリストで"
            "書いてください",
        ),
        (
            'say ends_with_any("卵", [1]);',
            "ends_with_any の候補は空でない文字列のリストで"
            "書いてください",
        ),
        (
            'say starts_with_any("卵", "卵");',
            "starts_with_any に渡せるのはリストだけです",
        ),
        (
            "say first_unique_char(1);",
            "first_unique_char に渡せるのは文字列だけです",
        ),
        (
            "say last_unique_char(1);",
            "last_unique_char に渡せるのは文字列だけです",
        ),
        (
            "say alternating_case(1);",
            "alternating_case に渡せるのは文字列だけです",
        ),
        (
            "say rot13_text(1);",
            "rot13_text に渡せるのは文字列だけです",
        ),
        (
            'say caesar_shift("egg", 1.5);',
            "caesar_shift のずらす数は整数で書いてください",
        ),
        (
            'say caesar_shift("egg", "3");',
            "caesar_shift のずらす数は数値で書いてください",
        ),
        (
            'say mask_text("09012345678", -1);',
            "mask_text の残す文字数は 0 以上で書いてください",
        ),
        (
            'say mask_text("09012345678", 1.5);',
            "mask_text の残す文字数は整数で書いてください",
        ),
        (
            "say remove_empty_lines(1);",
            "remove_empty_lines に渡せるのは文字列だけです",
        ),
        (
            "say sort_lines(1);",
            "sort_lines に渡せるのは文字列だけです",
        ),
        (
            "say unique_lines(1);",
            "unique_lines に渡せるのは文字列だけです",
        ),
        (
            "say is_pangram(1);",
            "is_pangram に渡せるのは文字列だけです",
        ),
        (
            "say is_isogram(1);",
            "is_isogram に渡せるのは文字列だけです",
        ),
        (
            'say rot13_text("egg", "milk");',
            "rot13_text の引数は 1 個ですが、2 個渡されています",
        ),
        (
            'say caesar_shift("egg");',
            "caesar_shift の引数は 2 個ですが、1 個渡されています",
        ),
    ],
)
def test_string_expansion8_errors(source, message):
    assert message in _error(source)


def test_string_expansion8_error_has_line_and_is_rescuable(capsys):
    out = _run(
        "try {\n"
        '  say mask_text("09012345678", -1);\n'
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == (
        "AURORA: line 2: mask_text の残す文字数は 0 以上で"
        "書いてください\n"
    )


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe starts_with_any(text, parts) { serve "自前"; }'
        ' recipe mask_text(text) { serve "自前"; }'
        ' recipe sort_lines(text) { serve "自前"; }'
        ' recipe is_pangram(text) { serve "自前"; }'
        'say starts_with_any("卵", ["卵"]);'
        'say mask_text("09012345678");'
        'say sort_lines("卵");'
        'say is_pangram("egg");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 4


# 📌 CLI と対話モード
def test_cli_runs_lettering_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "lettering.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 残す文字数は 0 以上です\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion8(capsys):
    lines = iter(
        [
            ":help",
            'rot13_text("egg")',
            'mask_text("09012345678", 3)',
            'is_pangram("egg")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "starts_with_any" in out
    assert "is_isogram" in out
    assert out.endswith("rtt\n090*****678\nfalse\n")
