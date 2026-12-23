"""Phase 21 重複除去と集合演算のテスト（#21）。

unique / union / intersection / difference /
symmetric_difference を、最初に現れた順を保つこと・比べ方が
== と同じであること・元のリストを変えないこと・形の違う
指定の日本語エラーと合わせて確認する。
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


# 📌 重複除去
def test_unique_keeps_first_occurrence_order(capsys):
    out = _run(
        'say unique(["卵", "牛乳", "卵", "小麦粉", "牛乳"]);'
        "say unique([3, 1, 3, 2, 1]);"
        "say unique([]);"
        "say unique([7]);",
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: [3, 1, 2]\n"
        "AURORA: []\n"
        "AURORA: [7]\n"
    )


def test_unique_comparison_matches_equality(capsys):
    # 🧺 1 と 1.0 は同じ、1 と true は別。入れ子は中身で比べ、
    # 辞書はキーの並びが違っても同じものとして扱う。
    out = _run(
        "say unique([1, 1.0, true, 1]);"
        "say unique([[1, 2], [1, 2], [2, 1]]);"
        'say unique([{"卵": 2, "牛乳": 1}, {"牛乳": 1, "卵": 2}]);',
        capsys,
    )

    assert out == (
        "AURORA: [1, true]\n"
        "AURORA: [[1, 2], [2, 1]]\n"
        'AURORA: [{"卵": 2, "牛乳": 1}]\n'
    )


def test_unique_keeps_original(capsys):
    out = _run(
        "add xs = [1, 1, 2];"
        "add cleaned = unique(xs);"
        "push(cleaned, 3);"
        "say xs;"
        "say cleaned;",
        capsys,
    )

    assert out == "AURORA: [1, 1, 2]\nAURORA: [1, 2, 3]\n"


def test_unique_returns_same_elements(capsys):
    # 🧺 返るリストは新しいが、中の辞書は元の辞書そのもの
    # （参照で受け渡す既存の流儀）。
    out = _run(
        'add egg = {"名前": "卵", "個数": 2};'
        'add cleaned = unique([egg, {"名前": "卵", "個数": 2}]);'
        'cleaned[0]["個数"] = 5;'
        'say egg["個数"];',
        capsys,
    )

    assert out == "AURORA: 5\n"


# 📌 集合演算
def test_union(capsys):
    out = _run(
        'say union(["卵", "牛乳"], ["牛乳", "砂糖", "卵"]);'
        "say union([1, 1, 2], [2, 3, 3]);"
        "say union([], [1, 1]);"
        "say union([1, 1], []);"
        "say union([], []);",
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "砂糖"]\n'
        "AURORA: [1, 2, 3]\n"
        "AURORA: [1]\n"
        "AURORA: [1]\n"
        "AURORA: []\n"
    )


def test_intersection(capsys):
    out = _run(
        'say intersection(["卵", "牛乳", "卵", "小麦粉"],'
        ' ["牛乳", "卵", "砂糖"]);'
        "say intersection([1, 2, 3], [4, 5]);"
        "say intersection([], [1]);"
        "say intersection([1], []);",
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


def test_difference(capsys):
    out = _run(
        'say difference(["卵", "牛乳", "卵", "小麦粉"], ["牛乳"]);'
        "say difference([1, 2, 3], [1, 2, 3]);"
        "say difference([], [1]);"
        "say difference([1, 1], []);",
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "小麦粉"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [1]\n"
    )


def test_symmetric_difference(capsys):
    out = _run(
        'say symmetric_difference(["卵", "牛乳", "小麦粉"],'
        ' ["牛乳", "砂糖"]);'
        "say symmetric_difference([1, 2], [2, 1]);"
        "say symmetric_difference([], [1, 1]);"
        "say symmetric_difference([1, 1], []);",
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "小麦粉", "砂糖"]\n'
        "AURORA: []\n"
        "AURORA: [1]\n"
        "AURORA: [1]\n"
    )


def test_set_ops_keep_originals(capsys):
    out = _run(
        "add xs = [1, 1, 2];"
        "add ys = [2, 3, 3];"
        "add merged = union(xs, ys);"
        "push(merged, 4);"
        "say xs;"
        "say ys;"
        "say merged;",
        capsys,
    )

    assert out == (
        "AURORA: [1, 1, 2]\n"
        "AURORA: [2, 3, 3]\n"
        "AURORA: [1, 2, 3, 4]\n"
    )


def test_set_ops_comparison_matches_equality(capsys):
    out = _run(
        "say intersection([1, true], [1.0]);"
        "say difference([1, true], [true]);"
        "say union([[1], {\"卵\": 2}], [[1], {\"卵\": 2}]);",
        capsys,
    )

    assert out == (
        "AURORA: [1]\n"
        "AURORA: [1]\n"
        'AURORA: [[1], {"卵": 2}]\n'
    )


def test_set_ops_with_self_referential_list(capsys):
    # 🧺 自分自身を含むリスト同士でも止まらずに比べられる。
    out = _run(
        "add xs = [1];"
        "push(xs, xs);"
        "add ys = [1];"
        "push(ys, ys);"
        "say count(unique([xs, ys]));"
        "say count(intersection([xs], [ys]));",
        capsys,
    )

    assert out == "AURORA: 1\nAURORA: 1\n"


# 📌 エラーと後方互換
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say unique("abc");', "unique に渡せるのはリストだけです"),
        ("say unique(1);", "unique に渡せるのはリストだけです"),
        ("say unique();", "unique の引数は 1 個ですが"),
        ("say unique([1], [2]);", "unique の引数は 1 個ですが"),
        ('say union("abc", [1]);', "union に渡せるのはリストだけです"),
        ('say union([1], "abc");', "union に渡せるのはリストだけです"),
        ("say union([1]);", "union の引数は 2 個ですが"),
        (
            "say intersection([1], 2);",
            "intersection に渡せるのはリストだけです",
        ),
        (
            "say difference([1], [2], [3]);",
            "difference の引数は 2 個ですが",
        ),
        (
            'say symmetric_difference({"卵": 2}, [1]);',
            "symmetric_difference に渡せるのはリストだけです",
        ),
    ],
)
def test_set_ops_errors(source, message):
    with pytest.raises(RuntimeError, match=message):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_error_has_line_number():
    source = 'add xs = [1];\nsay union(xs, "abc");'

    with pytest.raises(RuntimeError, match="line 2: union に渡せるのは"):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_user_recipe_overrides_unique(capsys):
    out = _run(
        "recipe unique(xs) { serve 99; }"
        "say unique([1, 1]);",
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_try_rescue_catches_set_ops_error(capsys):
    out = _run(
        'try { say unique("abc"); } rescue problem { say problem; }',
        capsys,
    )

    assert "unique に渡せるのはリストだけです" in out


def test_repl_set_ops_and_help(capsys):
    out = _run_repl(
        ":help\nunique([1, 1, 2])\nunion([1, 2], [2, 3])\n:quit\n",
        capsys,
    )

    assert "unique" in out
    assert "[1, 2]" in out
    assert "[1, 2, 3]" in out


# 📌 CLI の E2E
def test_cli_set_ops(tmp_path):
    program = tmp_path / "gathering.asl"
    program.write_text(
        'add mine = ["卵", "牛乳", "卵"];\n'
        'say unique(mine);\n'
        'say union(mine, ["牛乳", "砂糖"]);\n'
        'say difference(mine, ["牛乳"]);\n',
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
    assert result.stdout == (
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["卵", "牛乳", "砂糖"]\n'
        'AURORA: ["卵"]\n'
    )
