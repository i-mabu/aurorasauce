"""Phase 104 文字列の拡充 9 のテスト（#104）。

find_any / find_last_any / count_any / replace_any /
remove_any / split_any / trim_chars / trim_left_chars /
trim_right_chars / hiragana_to_katakana /
katakana_to_hiragana / is_hiragana / is_katakana を、
字句解析から評価・CLI・対話モードまで通して確認する。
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


# 📌 候補リストによる検索
def test_find_and_count_any(capsys):
    out = _run(
        'say find_any("卵と牛乳と砂糖", ["砂糖", "牛乳"]);'
        'say find_any("卵", ["牛乳"]);'
        'say find_any("卵", []);'
        'say find_last_any("卵と牛乳と卵", ["牛乳", "卵"]);'
        'say find_last_any("aaa", ["aa"]);'
        'say find_last_any("卵", []);'
        'say count_any("たまごたまご", ["たま", "たまご"]);'
        'say count_any("aaa", ["aa"]);'
        'say count_any("卵卵", ["卵", "卵"]);'
        'say count_any("卵", []);',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: -1\n"
        "AURORA: -1\n"
        "AURORA: 5\n"
        "AURORA: 1\n"
        "AURORA: -1\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
    )


# 📌 候補リストによる置き換え・取り除き・分割
def test_replace_remove_and_split_any(capsys):
    out = _run(
        'say replace_any("卵、牛乳、砂糖", ["、", "。"], "・");'
        'say replace_any("たまご", ["たま", "たまご"], "卵");'
        'say replace_any("卵", [], "牛乳");'
        'say remove_any("卵、牛乳。", ["、", "。"]);'
        'say remove_any("卵", []);'
        'say split_any("卵,牛乳;砂糖", [",", ";"]);'
        'say split_any(",卵,,牛乳,", [","]);'
        'say split_any("卵", []);'
        'say split_any("", [","]);',
        capsys,
    )

    assert out == (
        "AURORA: 卵・牛乳・砂糖\n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: 卵牛乳\n"
        "AURORA: 卵\n"
        'AURORA: ["卵", "牛乳", "砂糖"]\n'
        'AURORA: ["", "卵", "", "牛乳", ""]\n'
        'AURORA: ["卵"]\n'
        'AURORA: [""]\n'
    )


# 📌 指定した文字の取り除き
def test_trim_chars(capsys):
    out = _run(
        'say trim_chars("***卵焼き***", "*");'
        'say trim_chars("ab卵ba", "ab");'
        'say trim_chars("卵", "");'
        'say trim_left_chars("  卵焼き  ", " ");'
        'say trim_right_chars("  卵焼き  ", " ");'
        'say trim_left_chars("卵", "");'
        'say trim_right_chars("卵", "");',
        capsys,
    )

    assert out == (
        "AURORA: 卵焼き\n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: 卵焼き  \n"
        "AURORA:   卵焼き\n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
    )


# 📌 ひらがなとカタカナの変換と判定
def test_kana_conversion_and_predicates(capsys):
    out = _run(
        'say hiragana_to_katakana("たまごやき");'
        'say katakana_to_hiragana("タマゴヤキ");'
        'say hiragana_to_katakana("卵とmilkー");'
        'say katakana_to_hiragana("卵トMILKー");'
        'say hiragana_to_katakana("ゝゞ");'
        'say katakana_to_hiragana("ヽヾ");'
        'say is_hiragana("たまご");'
        'say is_hiragana("タマゴ");'
        'say is_hiragana("たまごー");'
        'say is_hiragana("");'
        'say is_katakana("タマゴ");'
        'say is_katakana("たまご");'
        'say is_katakana("タマゴ・ヤキ");'
        'say is_katakana("");',
        capsys,
    )

    assert out == (
        "AURORA: タマゴヤキ\n"
        "AURORA: たまごやき\n"
        "AURORA: 卵トmilkー\n"
        "AURORA: 卵とMILKー\n"
        "AURORA: ヽヾ\n"
        "AURORA: ゝゞ\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 形の違う入力のエラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say find_any("卵", [""]);',
            "find_any の候補は空でない文字列のリストで"
            "書いてください",
        ),
        (
            'say find_last_any("卵", [1]);',
            "find_last_any の候補は空でない文字列のリストで"
            "書いてください",
        ),
        (
            'say count_any("卵", "卵");',
            "count_any に渡せるのはリストだけです",
        ),
        (
            'say replace_any("卵", ["卵"], 1);',
            "replace_any に渡せるのは文字列だけです",
        ),
        (
            'say remove_any(1, ["卵"]);',
            "remove_any に渡せるのは文字列だけです",
        ),
        (
            'say split_any("卵", [true]);',
            "split_any の候補は空でない文字列のリストで"
            "書いてください",
        ),
        (
            'say trim_chars("卵", 1);',
            "trim_chars に渡せるのは文字列だけです",
        ),
        (
            "say trim_left_chars(1, \" \");",
            "trim_left_chars に渡せるのは文字列だけです",
        ),
        (
            "say trim_right_chars(1, \" \");",
            "trim_right_chars に渡せるのは文字列だけです",
        ),
        (
            "say hiragana_to_katakana(1);",
            "hiragana_to_katakana に渡せるのは文字列だけです",
        ),
        (
            "say katakana_to_hiragana(1);",
            "katakana_to_hiragana に渡せるのは文字列だけです",
        ),
        (
            "say is_hiragana(1);",
            "is_hiragana に渡せるのは文字列だけです",
        ),
        (
            "say is_katakana(1);",
            "is_katakana に渡せるのは文字列だけです",
        ),
        (
            'say find_any("卵");',
            "find_any の引数は 2 個ですが、1 個渡されています",
        ),
        (
            'say replace_any("卵", ["卵"]);',
            "replace_any の引数は 3 個ですが、2 個渡されています",
        ),
    ],
)
def test_string_expansion9_errors(source, message):
    assert message in _error(source)


def test_string_expansion9_error_has_line_and_is_rescuable(capsys):
    out = _run(
        "try {\n"
        '  say find_any("卵", [""]);\n'
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == (
        "AURORA: line 2: find_any の候補は空でない"
        "文字列のリストで書いてください\n"
    )


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe find_any(text, parts) { serve "自前"; }'
        ' recipe trim_chars(text, chars) { serve "自前"; }'
        ' recipe hiragana_to_katakana(text) { serve "自前"; }'
        ' recipe is_katakana(text) { serve "自前"; }'
        'say find_any("卵", ["卵"]);'
        'say trim_chars("卵", "*");'
        'say hiragana_to_katakana("たまご");'
        'say is_katakana("タマゴ");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 4


# 📌 CLI と対話モード
def test_cli_runs_kana_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "kana.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 候補が空です\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion9(capsys):
    lines = iter(
        [
            ":help",
            'find_any("卵と牛乳", ["牛乳"])',
            'hiragana_to_katakana("たまご")',
            'is_katakana("タマゴ")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "find_any" in out
    assert "is_katakana" in out
    assert out.endswith("2\nタマゴ\ntrue\n")
