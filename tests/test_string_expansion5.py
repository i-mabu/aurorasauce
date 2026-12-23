"""Phase 60 文字列の拡充 5 のテスト（#60）。

snake_case / camel_case / kebab_case / normalize_text /
strip_accents / squeeze_chars / rotate_text / split_chunks /
split_sentences / partition_text / rpartition_text /
is_ascii / is_alphanumeric を、字句解析から評価・CLI・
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


# 📌 識別子形式への変換
def test_case_conversion(capsys):
    out = _run(
        'say snake_case("eggMilk");'
        'say snake_case("HTTPServer");'
        'say snake_case("Egg Milk-Powder");'
        'say snake_case("version2Update");'
        'say snake_case("");'
        'say snake_case(" -- ");'
        'say camel_case("egg_milk-powder");'
        'say camel_case("Egg Milk");'
        'say camel_case("egg");'
        'say camel_case("");'
        'say kebab_case("eggMilk Powder");'
        'say kebab_case("");',
        capsys,
    )

    assert out == (
        "AURORA: egg_milk\n"
        "AURORA: http_server\n"
        "AURORA: egg_milk_powder\n"
        "AURORA: version2_update\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: eggMilkPowder\n"
        "AURORA: eggMilk\n"
        "AURORA: egg\n"
        "AURORA: \n"
        "AURORA: egg-milk-powder\n"
        "AURORA: \n"
    )


# 📌 正規化とアクセント除去
def test_normalize_and_strip_accents(capsys):
    out = _run(
        'say normalize_text("ｶﾀｶﾅ", "NFKC");'
        'say count(normalize_text("が"));'
        'say count(normalize_text("が", "NFD"));'
        'say normalize_text("卵");'
        'say strip_accents("café");'
        'say strip_accents("がっこう");'
        'say strip_accents("卵");'
        'say strip_accents("");',
        capsys,
    )

    assert out == (
        "AURORA: カタカナ\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: 卵\n"
        "AURORA: cafe\n"
        "AURORA: かっこう\n"
        "AURORA: 卵\n"
        "AURORA: \n"
    )


# 📌 連続の圧縮と回転
def test_squeeze_and_rotate(capsys):
    out = _run(
        'say squeeze_chars("たたたまごご");'
        'say squeeze_chars("aabbcc", "b");'
        'say squeeze_chars("卵");'
        'say squeeze_chars("");'
        'say rotate_text("たまご", 1);'
        'say rotate_text("たまご", -1);'
        'say rotate_text("たまご", 3);'
        'say rotate_text("たまご", 4);'
        'say rotate_text("", 2);'
        'say rotate_text("卵", 0);',
        capsys,
    )

    assert out == (
        "AURORA: たまご\n"
        "AURORA: aabcc\n"
        "AURORA: 卵\n"
        "AURORA: \n"
        "AURORA: まごた\n"
        "AURORA: ごたま\n"
        "AURORA: たまご\n"
        "AURORA: まごた\n"
        "AURORA: \n"
        "AURORA: 卵\n"
    )


# 📌 分割（塊・文・区切り）
def test_string_splitting(capsys):
    out = _run(
        'say split_chunks("たまごと牛乳", 3);'
        'say split_chunks("卵", 5);'
        'say split_chunks("", 2);'
        'say split_sentences("卵を割る。牛乳を入れる！");'
        'say split_sentences("よく混ぜる");'
        'say split_sentences("");'
        'say split_sentences("  ");'
        'say split_sentences("3.14 は円周率。次へ");'
        'say split_sentences("Wait... go?");'
        'say partition_text("材料: 卵: 2個", ": ");'
        'say partition_text("卵", ": ");'
        'say rpartition_text("材料: 卵: 2個", ": ");'
        'say rpartition_text("卵", ": ");',
        capsys,
    )

    assert out == (
        'AURORA: ["たまご", "と牛乳"]\n'
        'AURORA: ["卵"]\n'
        "AURORA: []\n"
        'AURORA: ["卵を割る。", "牛乳を入れる！"]\n'
        'AURORA: ["よく混ぜる"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["3.14 は円周率。", "次へ"]\n'
        'AURORA: ["Wait...", "go?"]\n'
        'AURORA: ["材料", ": ", "卵: 2個"]\n'
        'AURORA: ["卵", "", ""]\n'
        'AURORA: ["材料: 卵", ": ", "2個"]\n'
        'AURORA: ["", "", "卵"]\n'
    )


# 📌 判定（is_ascii / is_alphanumeric）
def test_string_judgement(capsys):
    out = _run(
        'say is_ascii("egg 123!");'
        'say is_ascii("");'
        'say is_ascii("卵");'
        'say is_ascii("café");'
        'say is_alphanumeric("卵2個");'
        'say is_alphanumeric("egg123");'
        'say is_alphanumeric("１２３");'
        'say is_alphanumeric("egg_milk");'
        'say is_alphanumeric("卵 牛乳");'
        'say is_alphanumeric("");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 形の違う入力は日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say snake_case(1);',
            "snake_case に渡せるのは文字列だけです",
        ),
        (
            'say normalize_text("卵", "NFZ");',
            'normalize_text の形式は "NFC" / "NFD" / '
            '"NFKC" / "NFKD" のどれかで書いてください',
        ),
        (
            'say normalize_text("卵", 1);',
            "normalize_text に渡せるのは文字列だけです",
        ),
        (
            'say squeeze_chars("卵", "");',
            "squeeze_chars の対象文字は空にできません",
        ),
        (
            'say squeeze_chars("卵", 1);',
            "squeeze_chars に渡せるのは文字列だけです",
        ),
        (
            'say rotate_text("卵", 1.5);',
            "rotate_text の回す文字数は整数で書いてください",
        ),
        (
            'say rotate_text("卵", "1");',
            "rotate_text の回す文字数は数値で書いてください",
        ),
        (
            'say split_chunks("卵", 0);',
            "split_chunks の塊の文字数は 1 以上で書いてください",
        ),
        (
            'say split_chunks("卵", -2);',
            "split_chunks の塊の文字数は 1 以上で書いてください",
        ),
        (
            'say split_chunks("卵", 1000001);',
            "split_chunks の塊の文字数は 1000000 までです",
        ),
        (
            'say partition_text("卵", "");',
            "partition_text の区切りは空にできません",
        ),
        (
            'say rpartition_text("卵", "");',
            "rpartition_text の区切りは空にできません",
        ),
        (
            "say is_ascii(1);",
            "is_ascii に渡せるのは文字列だけです",
        ),
    ],
)
def test_string_expansion5_errors(source, message):
    assert message in _error(source)


def test_string_expansion5_error_has_line_and_is_rescuable(capsys):
    out = _run(
        "try {\n"
        '  say split_chunks("卵", 0);\n'
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == (
        "AURORA: line 2: split_chunks の塊の文字数は "
        "1 以上で書いてください\n"
    )


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe snake_case(text) { serve "自前"; }'
        ' recipe normalize_text(text) { serve "自前"; }'
        ' recipe split_chunks(text, size) { serve "自前"; }'
        ' recipe is_ascii(text) { serve "自前"; }'
        ' say snake_case("eggMilk");'
        ' say normalize_text("卵");'
        ' say split_chunks("卵", 1);'
        ' say is_ascii("egg");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 4


# 📌 CLI と対話モード
def test_cli_runs_naming_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "naming.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 塊の文字数は 1 以上です\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion5(capsys):
    lines = iter(
        [
            ":help",
            'snake_case("eggMilk")',
            'split_sentences("卵を割る。次へ")',
            'is_ascii("egg")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "snake_case" in out
    assert "is_alphanumeric" in out
    assert out.endswith(
        'egg_milk\n["卵を割る。", "次へ"]\ntrue\n'
    )
