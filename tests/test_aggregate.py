"""Phase 22 集計（グループ化・数え上げ）のテスト（#22）。

tally / group_by / count_by を、最初に現れた順を保つこと・
比べ方が == と同じであること・元のリストを変えないこと・
形の違う指定の日本語エラーと合わせて確認する。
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


# 📌 値ごとの件数
def test_tally_counts_in_first_occurrence_order(capsys):
    out = _run(
        'say tally(["卵", "牛乳", "卵", "小麦粉", "牛乳", "卵"]);'
        "say tally([3, 1, 3]);"
        "say tally([]);"
        "say tally([7]);",
        capsys,
    )

    assert out == (
        'AURORA: [{"value": "卵", "count": 3}, '
        '{"value": "牛乳", "count": 2}, '
        '{"value": "小麦粉", "count": 1}]\n'
        'AURORA: [{"value": 3, "count": 2}, '
        '{"value": 1, "count": 1}]\n'
        "AURORA: []\n"
        'AURORA: [{"value": 7, "count": 1}]\n'
    )


def test_tally_comparison_matches_equality(capsys):
    # 🧺 1 と 1.0 は同じ、1 と true は別。入れ子は中身で比べ、
    # 辞書はキーの並びが違っても同じものとして数える。
    out = _run(
        "say tally([1, 1.0, true, 1]);"
        "say tally([[1, 2], [1, 2], [2, 1]]);"
        'say tally([{"卵": 2, "牛乳": 1}, {"牛乳": 1, "卵": 2}]);',
        capsys,
    )

    assert out == (
        'AURORA: [{"value": 1, "count": 3}, '
        '{"value": true, "count": 1}]\n'
        'AURORA: [{"value": [1, 2], "count": 2}, '
        '{"value": [2, 1], "count": 1}]\n'
        'AURORA: [{"value": {"卵": 2, "牛乳": 1}, "count": 2}]\n'
    )


def test_tally_keeps_original_and_returns_new_entries(capsys):
    out = _run(
        "add xs = [1, 1, 2];"
        "add counted = tally(xs);"
        'counted[0]["count"] = 99;'
        "push(counted, 3);"
        "say xs;"
        "say tally(xs);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 1, 2]\n"
        'AURORA: [{"value": 1, "count": 2}, '
        '{"value": 2, "count": 1}]\n'
    )


def test_tally_value_is_the_original_element(capsys):
    # 🧺 結果の項目は新しい辞書だが、value は元の要素そのもの
    # （参照で受け渡す既存の流儀）。
    out = _run(
        'add egg = {"名前": "卵", "個数": 2};'
        'add counted = tally([egg, {"名前": "卵", "個数": 2}]);'
        'counted[0]["value"]["個数"] = 5;'
        'say egg["個数"];',
        capsys,
    )

    assert out == "AURORA: 5\n"


def test_tally_result_can_be_sorted_by_count(capsys):
    out = _run(
        'add counted = tally(["卵", "牛乳", "卵"]);'
        'say sort_by(counted, "count", "desc")[0]["value"];',
        capsys,
    )

    assert out == "AURORA: 卵\n"


# 📌 キーでまとめる・数える
def test_group_by_and_count_by(capsys):
    out = _run(
        "add stock = ["
        '{"名前": "卵", "置き場": "冷蔵庫"},'
        '{"名前": "小麦粉", "置き場": "棚"},'
        '{"名前": "牛乳", "置き場": "冷蔵庫"}];'
        'say count_by(stock, "置き場");'
        'add groups = group_by(stock, "置き場");'
        'say groups[0]["key"];'
        'say groups[0]["items"][1]["名前"];'
        'say groups[1]["items"][0]["名前"];'
        'say count_by([], "置き場");'
        'say group_by([], "置き場");',
        capsys,
    )

    assert out == (
        'AURORA: [{"key": "冷蔵庫", "count": 2}, '
        '{"key": "棚", "count": 1}]\n'
        "AURORA: 冷蔵庫\n"
        "AURORA: 牛乳\n"
        "AURORA: 小麦粉\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


def test_group_by_key_values_can_be_any_type(capsys):
    # 🧺 キーの値は文字列でなくてもよい。比べ方は == と同じで、
    # 1 と 1.0 は同じ組、1 と true は別の組になる。
    out = _run(
        'add rows = [{"種類": 1}, {"種類": 1.0}, {"種類": true},'
        ' {"種類": [1, 2]}, {"種類": [1, 2]}];'
        'say count_by(rows, "種類");',
        capsys,
    )

    assert out == (
        'AURORA: [{"key": 1, "count": 2}, '
        '{"key": true, "count": 1}, '
        '{"key": [1, 2], "count": 2}]\n'
    )


def test_group_by_keeps_original(capsys):
    out = _run(
        'add stock = [{"名前": "卵", "置き場": "冷蔵庫"}];'
        'add groups = group_by(stock, "置き場");'
        'push(groups[0]["items"], {"名前": "牛乳"});'
        'groups[0]["items"][0]["名前"] = "うずらの卵";'
        "say count(stock);"
        'say stock[0]["名前"];',
        capsys,
    )

    # 🧺 items は新しいリストなので元の長さは変わらないが、
    # 中の辞書は元の辞書そのもの。
    assert out == "AURORA: 1\nAURORA: うずらの卵\n"


def test_aggregate_with_self_referential_values(capsys):
    # 🧺 自分自身を含むリスト同士でも止まらずに数えられる。
    out = _run(
        "add xs = [1];"
        "push(xs, xs);"
        "add ys = [1];"
        "push(ys, ys);"
        "say tally([xs, ys])[0][\"count\"];"
        'add rows = [{"種類": xs}, {"種類": ys}];'
        'say count(group_by(rows, "種類"));'
        'say count_by(rows, "種類")[0]["count"];',
        capsys,
    )

    assert out == "AURORA: 2\nAURORA: 1\nAURORA: 2\n"


# 📌 エラーと後方互換
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say tally("abc");', "tally に渡せるのはリストだけです"),
        ("say tally(1);", "tally に渡せるのはリストだけです"),
        ("say tally();", "tally の引数は 1 個ですが"),
        ("say tally([1], [2]);", "tally の引数は 1 個ですが"),
        (
            'say group_by("abc", "種類");',
            "group_by に渡せるのはリストだけです",
        ),
        (
            "say group_by([], 1);",
            "group_by のキーは文字列で書いてください",
        ),
        (
            'say group_by([{"種類": "卵"}, 1], "種類");',
            "group_by できるのは辞書だけのリストです",
        ),
        (
            'say group_by([{"名前": "卵"}], "種類");',
            "キー '種類' は辞書にありません",
        ),
        ('say group_by([]);', "group_by の引数は 2 個ですが"),
        (
            'say count_by("abc", "種類");',
            "count_by に渡せるのはリストだけです",
        ),
        (
            "say count_by([], true);",
            "count_by のキーは文字列で書いてください",
        ),
        (
            'say count_by([1], "種類");',
            "count_by できるのは辞書だけのリストです",
        ),
        (
            'say count_by([{"名前": "卵"}], "種類");',
            "キー '種類' は辞書にありません",
        ),
        (
            'say count_by([], "種類", "余分");',
            "count_by の引数は 2 個ですが",
        ),
    ],
)
def test_aggregate_errors(source, message):
    with pytest.raises(RuntimeError, match=message):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_error_has_line_number():
    source = 'add rows = [{"名前": "卵"}];\nsay count_by(rows, "種類");'

    with pytest.raises(RuntimeError, match="line 2: キー '種類' は"):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_user_recipes_override_aggregate_builtins(capsys):
    out = _run(
        "recipe tally(xs) { serve 1; }"
        "recipe group_by(xs, key) { serve 2; }"
        "recipe count_by(xs, key) { serve 3; }"
        "say tally([1]);"
        'say group_by([], "種類");'
        'say count_by([], "種類");',
        capsys,
    )

    assert out == "AURORA: 1\nAURORA: 2\nAURORA: 3\n"


def test_try_rescue_catches_aggregate_error(capsys):
    out = _run(
        'try { say group_by([1], "種類"); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert "group_by できるのは辞書だけのリストです" in out


def test_repl_aggregate_and_help(capsys):
    out = _run_repl(
        ":help\n"
        'tally(["卵", "卵", "牛乳"])\n'
        'count_by([{"種類": "卵"}, {"種類": "卵"}], "種類")\n'
        ":quit\n",
        capsys,
    )

    assert "tally" in out
    assert "group_by" in out
    assert '[{"value": "卵", "count": 2}, {"value": "牛乳", "count": 1}]' in out
    assert '[{"key": "卵", "count": 2}]' in out


# 📌 CLI の E2E
def test_cli_aggregate(tmp_path):
    program = tmp_path / "counting.asl"
    program.write_text(
        'add basket = ["卵", "牛乳", "卵"];\n'
        "say tally(basket);\n"
        'add stock = [{"名前": "卵", "置き場": "冷蔵庫"},'
        ' {"名前": "小麦粉", "置き場": "棚"},'
        ' {"名前": "牛乳", "置き場": "冷蔵庫"}];\n'
        'say count_by(stock, "置き場");\n'
        'say group_by(stock, "置き場")[0]["items"][1]["名前"];\n',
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
        'AURORA: [{"value": "卵", "count": 2}, '
        '{"value": "牛乳", "count": 1}]\n'
        'AURORA: [{"key": "冷蔵庫", "count": 2}, '
        '{"key": "棚", "count": 1}]\n'
        "AURORA: 牛乳\n"
    )
