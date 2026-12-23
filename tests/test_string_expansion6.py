"""Phase 71 文字列の拡充 6 のテスト（#71）。

pascal_case / constant_case / sentence_case / initials /
first_word / last_word / longest_word / shortest_word /
char_counts / most_common_char / edit_distance /
contains_any / contains_all を、字句解析から評価・CLI・
対話モードまで通して確認する。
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


# 📌 識別子形式と文頭形式への変換
def test_case_conversion(capsys):
    out = _run(
        'say pascal_case("egg milk-powder");'
        'say pascal_case("HTTPServer");'
        'say pascal_case("");'
        'say pascal_case(" -- ");'
        'say constant_case("eggMilk HTTPServer");'
        'say constant_case("");'
        'say sentence_case("  eGG milk ");'
        'say sentence_case("卵 MILK");'
        'say sentence_case("");'
        'say sentence_case("   ");',
        capsys,
    )

    assert out == (
        "AURORA: EggMilkPowder\n"
        "AURORA: HttpServer\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: EGG_MILK_HTTP_SERVER\n"
        "AURORA: \n"
        "AURORA: Egg milk\n"
        "AURORA: 卵 milk\n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 頭文字と単語の抽出
def test_initials_and_words(capsys):
    out = _run(
        'say initials("Egg Milk Powder");'
        'say initials("egg milk", ".");'
        'say initials("卵 牛乳");'
        'say initials("");'
        'say initials("   ", ".");'
        'say first_word("  卵 牛乳 砂糖  ");'
        'say last_word("卵 牛乳 砂糖");'
        'say longest_word("egg milk powder");'
        'say longest_word("milk egg");'
        'say shortest_word("egg milk powder");'
        'say shortest_word("milk egg");'
        'say first_word("");'
        'say last_word("   ");'
        'say longest_word("");'
        'say shortest_word("");',
        capsys,
    )

    assert out == (
        "AURORA: EMP\n"
        "AURORA: E.M\n"
        "AURORA: 卵牛\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: 卵\n"
        "AURORA: 砂糖\n"
        "AURORA: powder\n"
        "AURORA: milk\n"
        "AURORA: egg\n"
        "AURORA: egg\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 文字の集計
def test_char_counts_and_most_common(capsys):
    out = _run(
        'say char_counts("たまごた");'
        'say char_counts("");'
        'say char_counts("a a");'
        'say most_common_char("たまごた");'
        'say most_common_char("abca");'
        'say most_common_char("baab");'
        'say most_common_char("卵");',
        capsys,
    )

    assert out == (
        'AURORA: {"た": 2, "ま": 1, "ご": 1}\n'
        "AURORA: {}\n"
        'AURORA: {"a": 2, " ": 1}\n'
        "AURORA: た\n"
        "AURORA: a\n"
        "AURORA: b\n"
        "AURORA: 卵\n"
    )


# 📌 編集距離
def test_edit_distance(capsys):
    out = _run(
        'say edit_distance("kitten", "sitting");'
        'say edit_distance("卵", "卵");'
        'say edit_distance("", "卵牛乳");'
        'say edit_distance("卵牛乳", "");'
        'say edit_distance("", "");'
        'say edit_distance("たまご", "たまねぎ");',
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
    )


# 📌 候補の包含判定
def test_contains_any_and_all(capsys):
    out = _run(
        'say contains_any("卵と牛乳", ["砂糖", "牛乳"]);'
        'say contains_any("卵と牛乳", ["砂糖", "塩"]);'
        'say contains_any("卵", []);'
        'say contains_all("卵と牛乳", ["卵", "牛乳"]);'
        'say contains_all("卵と牛乳", ["卵", "砂糖"]);'
        'say contains_all("卵", []);',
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


# 📌 形の違う入力のエラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say pascal_case(1);",
            "pascal_case に渡せるのは文字列だけです",
        ),
        (
            "say constant_case(1);",
            "constant_case に渡せるのは文字列だけです",
        ),
        (
            "say sentence_case(1);",
            "sentence_case に渡せるのは文字列だけです",
        ),
        (
            'say initials("egg milk", 1);',
            "initials に渡せるのは文字列だけです",
        ),
        (
            "say first_word(1);",
            "first_word に渡せるのは文字列だけです",
        ),
        (
            "say char_counts(1);",
            "char_counts に渡せるのは文字列だけです",
        ),
        (
            'say most_common_char("");',
            "most_common_char は空の文字列には使えません",
        ),
        (
            'say edit_distance("卵", 1);',
            "edit_distance に渡せるのは文字列だけです",
        ),
        (
            'say contains_any("卵", "卵");',
            "contains_any に渡せるのはリストだけです",
        ),
        (
            'say contains_any("卵", [""]);',
            "contains_any の候補は空でない文字列のリストで"
            "書いてください",
        ),
        (
            'say contains_all("卵", [1]);',
            "contains_all の候補は空でない文字列のリストで"
            "書いてください",
        ),
        (
            'say pascal_case("egg", "milk");',
            "pascal_case の引数は 1 個ですが、2 個渡されています",
        ),
        (
            'say initials("egg", ".", ".");',
            "initials の引数は 1 個か 2 個ですが、"
            "3 個渡されています",
        ),
    ],
)
def test_string_expansion6_errors(source, message):
    assert message in _error(source)


def test_string_expansion6_error_has_line_and_is_rescuable(capsys):
    out = _run(
        "try {\n"
        '  say most_common_char("");\n'
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == (
        "AURORA: line 2: most_common_char は空の文字列には"
        "使えません\n"
    )


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe pascal_case(text) { serve "自前"; }'
        ' recipe initials(text) { serve "自前"; }'
        ' recipe edit_distance(a, b) { serve "自前"; }'
        ' recipe contains_any(text, parts) { serve "自前"; }'
        ' say pascal_case("egg milk");'
        ' say initials("egg milk");'
        ' say edit_distance("egg", "milk");'
        ' say contains_any("卵", ["卵"]);',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 4


# 📌 CLI と対話モード
def test_cli_runs_wording_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "wording.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 空の文字列には使えません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion6(capsys):
    lines = iter(
        [
            ":help",
            'pascal_case("egg milk")',
            'initials("egg milk", ".")',
            'edit_distance("egg", "eggs")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "pascal_case" in out
    assert "contains_all" in out
    assert out.endswith("EggMilk\nE.M\n1\n")
