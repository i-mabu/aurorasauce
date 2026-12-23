"""Phase 14 リスト操作の拡充のテスト（#14）。

並び替え（sort）・逆順（reverse）・検索（index_of / contains の
リスト対応）・合計（sum）・平均（average）を、元のリストを
変えないこと・混ざった型の日本語エラーと合わせて確認する。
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


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 並び替えと逆順
def test_sort_numbers_and_strings(capsys):
    out = _run(
        "say sort([3, 1, 2.5, -1]);"
        'say sort(["牛乳", "卵", "小麦粉"]);'
        "say sort([]);"
        "say sort([7]);",
        capsys,
    )

    assert out == (
        "AURORA: [-1, 1, 2.5, 3]\n"
        'AURORA: ["卵", "小麦粉", "牛乳"]\n'
        "AURORA: []\n"
        "AURORA: [7]\n"
    )


def test_sort_and_reverse_keep_original(capsys):
    out = _run(
        "add xs = [3, 1, 2];"
        "add sorted_xs = sort(xs);"
        "push(sorted_xs, 4);"
        "say xs;"
        "say reverse(xs);"
        "say xs;"
        "say reverse([]);",
        capsys,
    )

    assert out == (
        "AURORA: [3, 1, 2]\n"
        "AURORA: [2, 1, 3]\n"
        "AURORA: [3, 1, 2]\n"
        "AURORA: []\n"
    )


def test_reverse_any_types(capsys):
    out = _run('say reverse([1, "卵", true, [2]]);', capsys)

    assert out == 'AURORA: [[2], true, "卵", 1]\n'


# 📌 検索
def test_index_of_and_contains(capsys):
    out = _run(
        'add xs = ["卵", "牛乳", "卵"];'
        'say index_of(xs, "牛乳");'
        'say index_of(xs, "卵");'
        'say index_of(xs, "豆乳");'
        'say contains(xs, "牛乳");'
        'say contains(xs, "豆乳");'
        'say contains("オーロラ", "ーロ");',
        capsys,
    )

    assert out == (
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: -1\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


def test_search_uses_equality_rules(capsys):
    # 🧺 入れ子は中身で比べ、1 と true は別の値として扱う。
    out = _run(
        "say index_of([[1, 2], [3]], [3]);"
        'say contains([{"卵": 2}], {"卵": 2});'
        "say contains([1], true);"
        "say index_of([true], 1);",
        capsys,
    )

    assert out == (
        "AURORA: 1\n" "AURORA: true\n" "AURORA: false\n" "AURORA: -1\n"
    )


# 📌 合計と平均
def test_sum_and_average(capsys):
    out = _run(
        "say sum([1, 2, 3]);"
        "say sum([1.5, 2]);"
        "say sum([]);"
        "say average([1, 2, 3]);"
        "say average([10, 20]);",
        capsys,
    )

    assert out == (
        "AURORA: 6\n"
        "AURORA: 3.5\n"
        "AURORA: 0\n"
        "AURORA: 2.0\n"
        "AURORA: 15.0\n"
    )


# 📌 エラーと後方互換
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say sort([1, "卵"]);', "sort できるのは数値だけか"),
        ("say sort([true, false]);", "sort できるのは数値だけか"),
        ("say sort([[2], [1]]);", "sort できるのは数値だけか"),
        ('say sort("abc");', "sort に渡せるのはリストだけです"),
        ('say reverse("abc");', "reverse に渡せるのはリストだけです"),
        ("say index_of(1, 1);", "index_of に渡せるのはリストだけです"),
        ("say contains(1, 1);", "contains に渡せるのは文字列かリスト"),
        ('say sum([1, "卵"]);', "sum できるのは数値だけのリストです"),
        ("say sum([true]);", "sum できるのは数値だけのリストです"),
        (
            "say average([1, true]);",
            "average できるのは数値だけのリストです",
        ),
        ("say average([]);", "空のリストの平均は求められません"),
        ("say sum(1);", "sum に渡せるのはリストだけです"),
        ("say sort([1], [2]);", 'sort の向きは "asc" か "desc"'),
        ("say index_of([1]);", "index_of の引数は 2 個ですが"),
    ],
)
def test_list_ops_errors(source, message):
    with pytest.raises(RuntimeError, match=message):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_error_has_line_number():
    source = "add xs = [1];\nsay sort([1, true]);"

    with pytest.raises(RuntimeError, match="line 2: sort"):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_user_recipe_overrides_builtin(capsys):
    out = _run(
        "recipe sort(xs) { serve 99; }"
        "recipe sum(xs) { serve 0; }"
        "say sort([2, 1]);"
        "say sum([1, 2]);",
        capsys,
    )

    assert out == "AURORA: 99\nAURORA: 0\n"


def test_try_rescue_catches_list_ops_error(capsys):
    out = _run(
        "try { say average([]); } rescue problem { say problem; }",
        capsys,
    )

    assert "空のリストの平均は求められません" in out


def test_repl_list_ops(capsys):
    out = _run_repl("sort([3, 1, 2])\nsum([1, 2])\n:quit\n", capsys)

    assert "[1, 2, 3]" in out
    assert "3" in out


# 📌 CLI の E2E
def test_cli_list_ops(tmp_path):
    program = tmp_path / "ops.asl"
    program.write_text(
        "add scores = [80, 95, 70];\n"
        "say sort(scores);\n"
        "say average(scores);\n",
        encoding="utf-8",
    )
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "AURORA: [70, 80, 95]\nAURORA: 81.66666666666667\n"
