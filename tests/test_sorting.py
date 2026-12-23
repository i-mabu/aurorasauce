"""Phase 20 並び替えの指定のテスト（#20）。

降順（sort の向き指定）と、辞書リストをキーで並び替える
sort_by を、元のリストを変えないこと・同じ値の並びが元の
順のままであること・形の違う指定の日本語エラーと合わせて
確認する。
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


# 📌 降順の並び替え
def test_sort_direction(capsys):
    out = _run(
        "say sort([3, 1, 2.5, -1]);"
        'say sort([3, 1, 2.5, -1], "asc");'
        'say sort([3, 1, 2.5, -1], "desc");'
        'say sort(["牛乳", "卵", "小麦粉"], "desc");'
        'say sort([], "desc");'
        'say sort([7], "desc");',
        capsys,
    )

    assert out == (
        "AURORA: [-1, 1, 2.5, 3]\n"
        "AURORA: [-1, 1, 2.5, 3]\n"
        "AURORA: [3, 2.5, 1, -1]\n"
        'AURORA: ["牛乳", "小麦粉", "卵"]\n'
        "AURORA: []\n"
        "AURORA: [7]\n"
    )


def test_sort_descending_keeps_original(capsys):
    out = _run(
        "add xs = [3, 1, 2];"
        'add sorted_xs = sort(xs, "desc");'
        "push(sorted_xs, 4);"
        "say xs;"
        "say sorted_xs;",
        capsys,
    )

    assert out == "AURORA: [3, 1, 2]\nAURORA: [3, 2, 1, 4]\n"


# 📌 キーでの並び替え
def test_sort_by_key(capsys):
    out = _run(
        "add people = ["
        '{"名前": "牛乳", "点数": 80},'
        '{"名前": "卵", "点数": 95},'
        '{"名前": "小麦粉", "点数": 70}];'
        'say sort_by(people, "点数");'
        'say sort_by(people, "点数", "asc");'
        'say sort_by(people, "点数", "desc");'
        'say sort_by(people, "名前");'
        "say people;",
        capsys,
    )

    assert out == (
        'AURORA: [{"名前": "小麦粉", "点数": 70}, '
        '{"名前": "牛乳", "点数": 80}, '
        '{"名前": "卵", "点数": 95}]\n'
        'AURORA: [{"名前": "小麦粉", "点数": 70}, '
        '{"名前": "牛乳", "点数": 80}, '
        '{"名前": "卵", "点数": 95}]\n'
        'AURORA: [{"名前": "卵", "点数": 95}, '
        '{"名前": "牛乳", "点数": 80}, '
        '{"名前": "小麦粉", "点数": 70}]\n'
        'AURORA: [{"名前": "卵", "点数": 95}, '
        '{"名前": "小麦粉", "点数": 70}, '
        '{"名前": "牛乳", "点数": 80}]\n'
        'AURORA: [{"名前": "牛乳", "点数": 80}, '
        '{"名前": "卵", "点数": 95}, '
        '{"名前": "小麦粉", "点数": 70}]\n'
    )


def test_sort_by_empty_and_single(capsys):
    out = _run(
        'say sort_by([], "点数");'
        'say sort_by([{"点数": 1}], "点数", "desc");',
        capsys,
    )

    assert out == 'AURORA: []\nAURORA: [{"点数": 1}]\n'


def test_sort_by_equal_keys_keep_original_order(capsys):
    # 🧺 降順でも同じ値同士は元の順のまま（reverse で
    # ひっくり返すのとは違う）。
    out = _run(
        "add people = ["
        '{"名前": "一", "点数": 90},'
        '{"名前": "二", "点数": 80},'
        '{"名前": "三", "点数": 90}];'
        'add ranked = sort_by(people, "点数", "desc");'
        "say ranked[0][\"名前\"];"
        "say ranked[1][\"名前\"];"
        "say ranked[2][\"名前\"];",
        capsys,
    )

    assert out == "AURORA: 一\nAURORA: 三\nAURORA: 二\n"


def test_sort_by_returns_same_dicts(capsys):
    # 🧺 返るリストは新しいが、中の辞書は元の辞書そのもの
    # （参照で受け渡す既存の流儀）。
    out = _run(
        'add egg = {"名前": "卵", "点数": 95};'
        'add milk = {"名前": "牛乳", "点数": 80};'
        'add ranked = sort_by([egg, milk], "点数");'
        'ranked[0]["点数"] = 100;'
        'say milk["点数"];',
        capsys,
    )

    assert out == "AURORA: 100\n"


# 📌 エラーと後方互換
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say sort([1, 2], "down");', 'sort の向きは "asc" か "desc"'),
        ("say sort([1, 2], true);", 'sort の向きは "asc" か "desc"'),
        ("say sort([1, 2], 1);", 'sort の向きは "asc" か "desc"'),
        (
            'say sort([1, "卵"], "desc");',
            "sort できるのは数値だけか",
        ),
        ('say sort("abc", "desc");', "sort に渡せるのはリストだけです"),
        (
            'say sort([1], "asc", "desc");',
            "sort の引数は 1 個か 2 個ですが",
        ),
        ("say sort();", "sort の引数は 1 個か 2 個ですが"),
        (
            "say sort_by([{\"点数\": 1}]);",
            "sort_by の引数は 2 個か 3 個ですが",
        ),
        (
            'say sort_by([{"点数": 1}], "点数", "asc", "desc");',
            "sort_by の引数は 2 個か 3 個ですが",
        ),
        (
            'say sort_by("abc", "点数");',
            "sort_by に渡せるのはリストだけです",
        ),
        (
            "say sort_by([{\"点数\": 1}], 1);",
            "sort_by のキーは文字列で",
        ),
        (
            'say sort_by([{"点数": 1}], "名前");',
            "キー '名前' は辞書にありません",
        ),
        (
            'say sort_by([{"点数": 1}, 2], "点数");',
            "sort_by できるのは辞書だけのリストです",
        ),
        (
            'say sort_by([{"点数": 1}, {"点数": "卵"}], "点数");',
            "sort_by できるのは、キーの値が数値だけか",
        ),
        (
            'say sort_by([{"点数": true}], "点数");',
            "sort_by できるのは、キーの値が数値だけか",
        ),
        (
            'say sort_by([{"点数": [1]}], "点数");',
            "sort_by できるのは、キーの値が数値だけか",
        ),
        (
            'say sort_by([{"点数": 1}], "点数", "down");',
            'sort_by の向きは "asc" か "desc"',
        ),
    ],
)
def test_sorting_errors(source, message):
    with pytest.raises(RuntimeError, match=message):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_error_has_line_number():
    source = 'add xs = [1];\nsay sort(xs, "down");'

    with pytest.raises(RuntimeError, match="line 2: sort の向きは"):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_user_recipe_overrides_sort_by(capsys):
    out = _run(
        "recipe sort_by(xs, key) { serve 99; }"
        'say sort_by([{"点数": 1}], "点数");',
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_try_rescue_catches_sorting_error(capsys):
    out = _run(
        'try { say sort([1], "down"); } rescue problem { say problem; }',
        capsys,
    )

    assert 'sort の向きは "asc" か "desc"' in out


def test_repl_sorting_and_help(capsys):
    out = _run_repl(
        ':help\nsort([3, 1, 2], "desc")\n'
        'sort_by([{"点数": 2}, {"点数": 1}], "点数")\n:quit\n',
        capsys,
    )

    assert "sort_by" in out
    assert "[3, 2, 1]" in out
    assert '[{"点数": 1}, {"点数": 2}]' in out


# 📌 CLI の E2E
def test_cli_sorting(tmp_path):
    program = tmp_path / "ranking.asl"
    program.write_text(
        "add scores = [80, 95, 70];\n"
        'say sort(scores, "desc");\n'
        'say sort_by([{"名前": "卵", "点数": 95}, '
        '{"名前": "牛乳", "点数": 80}], "点数", "desc");\n',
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
        "AURORA: [95, 80, 70]\n"
        'AURORA: [{"名前": "卵", "点数": 95}, '
        '{"名前": "牛乳", "点数": 80}]\n'
    )
