"""Phase 38 文字列の拡充 3 のテスト（#38）。

count_lines / count_words / find_last_text / replace_times /
remove_prefix / remove_suffix / trim_left / trim_right /
indent_lines / dedent_lines / number_lines / join_lines を、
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


# 📌 数え上げ（count_lines / count_words）
def test_count_lines_and_words(capsys):
    out = _run(
        'say count_lines("卵\n牛乳\n小麦粉");'
        'say count_lines("卵\n牛乳\n");'
        'say count_lines("卵\n\n牛乳");'
        'say count_lines("");'
        'say count_lines("\n");'
        'add memo = "卵\r\n牛乳\r小麦粉";'
        "say count_lines(memo);"
        'say count_words("卵 牛乳　小麦粉");'
        'say count_words("  卵\t牛乳\n小麦粉  ");'
        'say count_words("");'
        'say count_words(" 　 ");',
        capsys,
    )

    assert out == (
        "AURORA: 3\n"
        "AURORA: 2\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
    )


# 📌 最後の出現位置（find_last_text）
def test_find_last_text(capsys):
    out = _run(
        'say find_last_text("卵と牛乳と卵", "卵");'
        'say find_last_text("卵と牛乳", "砂糖");'
        'say find_last_text("aaa", "aa");'
        'say find_last_text("", "卵");',
        capsys,
    )

    assert out == (
        "AURORA: 5\nAURORA: -1\nAURORA: 1\nAURORA: -1\n"
    )


# 📌 回数を指定した置換（replace_times）
def test_replace_times(capsys):
    out = _run(
        'say replace_times("卵と卵と卵", "卵", "たまご", 0);'
        'say replace_times("卵と卵と卵", "卵", "たまご", 1);'
        'say replace_times("卵と卵と卵", "卵", "たまご", 2);'
        'say replace_times("卵と卵", "卵", "たまご", 99);'
        'say replace_times("aaa", "aa", "b", 2);'
        'say replace_times("卵", "砂糖", "塩", 1);'
        'say replace_times("卵と卵", "卵", "", 1);'
        'say replace_times("卵", "卵", "たまご", 1.0);',
        capsys,
    )

    assert out == (
        "AURORA: 卵と卵と卵\n"
        "AURORA: たまごと卵と卵\n"
        "AURORA: たまごとたまごと卵\n"
        "AURORA: たまごとたまご\n"
        "AURORA: ba\n"
        "AURORA: 卵\n"
        "AURORA: と卵\n"
        "AURORA: たまご\n"
    )


# 📌 先頭・末尾の取り除きと空白の除去
def test_remove_and_trim_sides(capsys):
    out = _run(
        'say remove_prefix("材料：卵", "材料：");'
        'say remove_prefix("卵", "材料：");'
        'say remove_prefix("卵", "");'
        'say remove_prefix("卵", "卵");'
        'say remove_suffix("卵です", "です");'
        'say remove_suffix("卵", "です");'
        'say remove_suffix("卵", "");'
        'say trim_left("　 卵  ");'
        'say trim_right("　 卵  ");'
        'say trim_left("");'
        'say trim_right("   ");',
        capsys,
    )

    assert out == (
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: \n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: 卵  \n"
        "AURORA: 　 卵\n"
        "AURORA: \n"
        "AURORA: \n"
    )


# 📌 行の字下げ・字上げ・番号付け
def test_indent_dedent_and_number_lines(capsys):
    out = _run(
        'say indent_lines("卵\n\n牛乳", "> ");'
        'say indent_lines("", "> ");'
        'say indent_lines("卵\n牛乳\n", "  ");'
        'say dedent_lines("  卵\n    牛乳\n  小麦粉");'
        'say dedent_lines("\t卵\n\t\t牛乳");'
        'say dedent_lines("　卵\n　牛乳");'
        'say dedent_lines("  卵\n\n  牛乳");'
        'say dedent_lines("卵\n牛乳");'
        'say dedent_lines("");'
        'say dedent_lines("  \n  ");'
        'say number_lines("卵\n\n牛乳");'
        'say number_lines("");'
        'say number_lines("卵\n");',
        capsys,
    )

    assert out == (
        "AURORA: > 卵\n\n> 牛乳\n"
        "AURORA: \n"
        "AURORA:   卵\n  牛乳\n"
        "AURORA: 卵\n  牛乳\n小麦粉\n"
        "AURORA: 卵\n\t牛乳\n"
        "AURORA: 卵\n牛乳\n"
        "AURORA: 卵\n\n牛乳\n"
        "AURORA: 卵\n牛乳\n"
        "AURORA: \n"
        "AURORA: \n\n"
        "AURORA: 1. 卵\n2.\n3. 牛乳\n"
        "AURORA: \n"
        "AURORA: 1. 卵\n"
    )


# 📌 行のリストの結合（join_lines）
def test_join_lines(capsys):
    out = _run(
        'say join_lines(["卵", "牛乳", "小麦粉"]);'
        'say join_lines(["卵"]);'
        "say join_lines([]);"
        'say split_lines(join_lines(["卵", "", "牛乳"]));',
        capsys,
    )

    assert out == (
        "AURORA: 卵\n牛乳\n小麦粉\n"
        "AURORA: 卵\n"
        "AURORA: \n"
        'AURORA: ["卵", "", "牛乳"]\n'
    )


# 📌 形の違う入力は行番号付き日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say count_lines(1);", "count_lines に渡せるのは文字列だけです"),
        ("say count_words([1]);", "count_words に渡せるのは文字列だけです"),
        (
            'say find_last_text("卵", "");',
            "find_last_text の探す文字列は空にできません",
        ),
        (
            "say find_last_text(1, \"卵\");",
            "find_last_text に渡せるのは文字列だけです",
        ),
        (
            'say find_last_text("卵", 1);',
            "find_last_text に渡せるのは文字列だけです",
        ),
        (
            'say replace_times("卵", "", "たまご", 1);',
            "replace_times の探す文字列は空にできません",
        ),
        (
            'say replace_times("卵", "卵", "たまご", -1);',
            "replace_times の回数は 0 以上で",
        ),
        (
            'say replace_times("卵", "卵", "たまご", 1.5);',
            "replace_times の回数は整数で",
        ),
        (
            'say replace_times("卵", "卵", "たまご", "1");',
            "replace_times の回数は数値で",
        ),
        (
            'say replace_times("卵", "卵", "たまご", true);',
            "replace_times の回数は数値で",
        ),
        (
            "say replace_times(1, \"卵\", \"たまご\", 1);",
            "replace_times に渡せるのは文字列だけです",
        ),
        (
            'say remove_prefix("卵", 1);',
            "remove_prefix に渡せるのは文字列だけです",
        ),
        (
            'say remove_suffix(1, "卵");',
            "remove_suffix に渡せるのは文字列だけです",
        ),
        ("say trim_left(1);", "trim_left に渡せるのは文字列だけです"),
        ("say trim_right(true);", "trim_right に渡せるのは文字列だけです"),
        (
            'say indent_lines("卵", 1);',
            "indent_lines に渡せるのは文字列だけです",
        ),
        (
            'say indent_lines("卵", ">\n");',
            "indent_lines の行頭に付ける文字列に改行は入れられません",
        ),
        (
            "say dedent_lines(1);",
            "dedent_lines に渡せるのは文字列だけです",
        ),
        (
            "say number_lines([1]);",
            "number_lines に渡せるのは文字列だけです",
        ),
        (
            'say join_lines("卵");',
            "join_lines に渡せるのはリストだけです",
        ),
        (
            'say join_lines(["卵", 1]);',
            "join_lines の 2 番目は文字列で書いてください",
        ),
        (
            'say join_lines(["卵\n牛乳"]);',
            "join_lines の 1 番目に改行は入れられません",
        ),
        ("say count_lines();", "count_lines の引数は 1 個ですが"),
        ('say count_words("卵", "牛乳");', "count_words の引数は 1 個ですが"),
        (
            'say replace_times("卵", "卵", "たまご");',
            "replace_times の引数は 4 個ですが",
        ),
        ("say join_lines();", "join_lines の引数は 1 個ですが"),
        (
            'say replace_times(repeat_text("a", 1000000), "a", "aa", 1);',
            "replace_times の結果は 1000000 文字までです",
        ),
        (
            'say indent_lines(repeat_text("卵\n", 500000), "> ");',
            "indent_lines の結果は 1000000 文字までです",
        ),
        (
            'say number_lines(repeat_text("卵\n", 400000));',
            "number_lines の結果は 1000000 文字までです",
        ),
        (
            'say join_lines([repeat_text("卵", 1000000), "卵"]);',
            "join_lines の結果は 1000000 文字までです",
        ),
    ],
)
def test_string_expansion3_errors(source, message):
    assert message in _error(source)


def test_string_expansion3_error_has_line_and_is_rescuable(capsys):
    out = _run(
        "try {\n"
        '  say replace_times("卵", "卵", "たまご", -1);\n'
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out == (
        "AURORA: line 2: replace_times の回数は "
        "0 以上で書いてください\n"
    )


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe count_lines(text) { serve "自前"; }'
        ' recipe replace_times(text, old, new, times) { serve "自前"; }'
        ' recipe indent_lines(text, prefix) { serve "自前"; }'
        ' recipe join_lines(lines) { serve "自前"; }'
        ' say count_lines("卵");'
        ' say replace_times("卵", "卵", "たまご", 1);'
        ' say indent_lines("卵", "> ");'
        ' say join_lines(["卵"]);',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 4


# 📌 CLI と対話モード
def test_cli_runs_memo_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "memo.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 回数が合いません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_string_expansion3(capsys):
    lines = iter(
        [
            ":help",
            'count_words("卵 牛乳")',
            'replace_times("卵と卵", "卵", "たまご", 1)',
            'join_lines(["卵", "牛乳"])',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "count_lines" in out
    assert "join_lines" in out
    assert out.endswith("2\nたまごと卵\n卵\n牛乳\n")
